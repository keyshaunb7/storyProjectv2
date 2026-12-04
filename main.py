import asyncio
import os
from contextlib import asynccontextmanager

import asyncpg
from ollama import ResponseError

from agents.plot_agent import PlotAgent
from agents.character_agent import CharacterAgent
from agents.dialogue_agent import DialogueAgent

from story_state import StoryState
from narrative_director import NarrativeDirector

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


@asynccontextmanager
async def lifespan(app):
    app.state.db = await asyncpg.create_pool(
        os.environ['DATABASE_URL']
    )

    async with app.state.db.acquire() as connection:
        with open('schema.sql') as schema:
            await connection.execute(schema.read())

    try:
        yield
    finally:
        await app.state.db.close()


app = FastAPI(lifespan=lifespan)


class Story(BaseModel):
    title: str = Field(min_length=1, max_length=255)


class Contribution(BaseModel):
    agent_name: str = Field(min_length=1, max_length=100)
    expected_version: int = Field(ge=1)
    content: str = Field(min_length=1, max_length=50000)


class Prompt(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)


@app.get('/health')
async def health():
    await app.state.db.fetchval('SELECT 1')
    return {'status': 'healthy'}


@app.post('/stories', status_code=201)
async def create(story: Story):

    row = await app.state.db.fetchrow(
        'INSERT INTO stories(title) VALUES($1) RETURNING *',
        story.title
    )

    return dict(row)


@app.get('/stories')
async def stories():

    return [
        dict(row)
        for row in await app.state.db.fetch(
            'SELECT * FROM stories ORDER BY story_id'
        )
    ]


@app.get('/stories/{sid}')
async def get(sid: int):

    row = await app.state.db.fetchrow(
        'SELECT * FROM stories WHERE story_id=$1',
        sid
    )

    if not row:
        raise HTTPException(404, 'Story not found')

    return dict(row)


@app.get('/stories/{sid}/contributions')
async def history(sid: int):

    await get(sid)

    return [
        dict(row)
        for row in await app.state.db.fetch(
            '''
            SELECT * FROM contributions
            WHERE story_id=$1
            ORDER BY version
            ''',
            sid
        )
    ]


@app.post('/stories/{sid}/contributions')
async def contribute(sid: int, data: Contribution):

    async with app.state.db.acquire() as connection:
        async with connection.transaction():

            row = await connection.fetchrow(
                """
                UPDATE stories
                SET content = CASE
                    WHEN content = '' THEN $1::text
                    ELSE content || E'\\n\\n' || $1::text
                END,
                version = version + 1,
                updated_at = now()
                WHERE story_id = $2
                AND version = $3
                RETURNING *
                """,
                data.content,
                sid,
                data.expected_version
            )

            if not row:

                current = await connection.fetchval(
                    'SELECT version FROM stories WHERE story_id = $1',
                    sid
                )

                if current is None:
                    raise HTTPException(404, 'Story not found')

                raise HTTPException(409, {
                    'current_version': current,
                    'message': 'Read latest story and reevaluate contribution'
                })

            await connection.execute(
                """
                INSERT INTO contributions
                    (story_id, agent_name, content, version)
                VALUES ($1, $2, $3, $4)
                """,
                sid,
                data.agent_name,
                data.content,
                row['version']
            )

    return dict(row)


@app.post('/stories/{sid}/generate')
async def generate(sid: int, data: Prompt):

    story = await get(sid)

    state = StoryState(
        premise=f"{story['title']}\nUser direction: {data.prompt}",
        events=[story['content']] if story['content'] else [],
        version=story['version']
    )

    event_count = len(state.events)

    director = NarrativeDirector(
        state,
        [
            PlotAgent(),
            CharacterAgent(),
            DialogueAgent()
        ]
    )

    print(f"Generating story {sid}", flush=True)

    try:
        await asyncio.to_thread(director.progress_story)

    except (ResponseError, ConnectionError, TimeoutError) as e:

        print(f"Ollama error: {e!r}", flush=True)

        raise HTTPException(
            502, 'Ollama generation failed'
        ) from e

    if len(state.events) == event_count:
        raise HTTPException(502, 'Agent returned no content')

    proposal = state.events[-1]

    if not proposal or not proposal.strip():
        raise HTTPException(502, 'Agent returned no content')

    print("Saving generated contribution", flush=True)

    return await contribute(
        sid,
        Contribution(
            agent_name='NarrativeDirector',
            expected_version=story['version'],
            content=proposal
        )
    )


@app.websocket('/ws/{sid}')
async def updates(ws: WebSocket, sid: int):

    await ws.accept()

    last = None

    try:
        while True:

            row = await app.state.db.fetchrow(
                'SELECT * FROM stories WHERE story_id=$1',
                sid
            )

            if not row:
                await ws.close(code=1008)
                return

            if row['version'] != last:

                await ws.send_json({
                    **dict(row),
                    'updated_at': row['updated_at'].isoformat()
                })

                last = row['version']

            await asyncio.sleep(0.5)

    except (WebSocketDisconnect, RuntimeError):
        pass


app.mount(
    '/',
    StaticFiles(directory='static', html=True),
    name='static'
)
