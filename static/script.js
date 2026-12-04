const element = id => document.getElementById(id);
let socket;
let storyId;

async function api(path, body) {
    const options = body === undefined ? {} : {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
    };
    const response = await fetch(path, options);
    const data = await response.json();
    if (!response.ok) {
        throw new Error(JSON.stringify(data.detail));
    }
    return data;
}

async function loadStories() {
    const stories = await api('/stories');
    element('stories').replaceChildren(
        ...stories.map(story => new Option(story.title, story.story_id))
    );
    if (stories.length) {
        connect(storyId || stories[0].story_id);
    } else {
        element('status').textContent = 'Create a story to connect';
    }
}

async function loadHistory(id, currentSocket) {
    const rows = await api(`/stories/${id}/contributions`);
    if (socket !== currentSocket) return;
    const items = rows.map(row => {
        const item = document.createElement('li');
        item.textContent = `v${row.version} — ${row.agent_name}: ${row.content}`;
        return item;
    });
    element('history').replaceChildren(...items);
}

function connect(id) {
    storyId = Number(id);
    if (socket) socket.close();
    element('stories').value = storyId;
    element('status').textContent = 'Connecting';
    const protocol = location.protocol === 'https:' ? 'wss' : 'ws';
    const currentSocket = new WebSocket(`${protocol}://${location.host}/ws/${storyId}`);
    socket = currentSocket;

    currentSocket.onopen = () => {
        if (socket === currentSocket) {
            element('status').textContent = 'Connected';
        }
    };
    currentSocket.onmessage = async event => {
        if (socket !== currentSocket) return;
        const story = JSON.parse(event.data);
        element('heading').textContent = story.title;
        element('version').textContent = 'Version ' + story.version;
        element('content').textContent = story.content || 'No story content yet.';
        try {
            await loadHistory(id, currentSocket);
        } catch (error) {
            element('message').textContent = error.message;
        }
    };
    currentSocket.onclose = () => {
        if (socket === currentSocket) {
            element('status').textContent = 'Disconnected — reconnecting';
            setTimeout(() => {
                if (socket === currentSocket) connect(id);
            }, 1500);
        }
    };
}

element('stories').onchange = () => connect(element('stories').value);
element('create').onclick = async () => {
    try {
        const story = await api('/stories', { title: element('title').value });
        storyId = story.story_id;
        await loadStories();
    } catch (error) {
        element('message').textContent = error.message;
    }
};
element('generate').onclick = async () => {
    if (!storyId) return;
    element('generate').disabled = true;
    element('message').textContent = 'Waiting for agents…';
    try {
        await api(`/stories/${storyId}/generate`, { prompt: element('prompt').value });
        element('message').textContent = 'Agent request completed';
    } catch (error) {
        element('message').textContent = error.message;
    } finally {
        element('generate').disabled = false;
    }
};
loadStories().catch(error => element('message').textContent = error.message);
