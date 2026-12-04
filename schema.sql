CREATE TABLE IF NOT EXISTS stories (
 story_id SERIAL PRIMARY KEY, title VARCHAR(255) NOT NULL,
 content TEXT NOT NULL DEFAULT '', version INT NOT NULL DEFAULT 1,
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS contributions (
 contribution_id SERIAL PRIMARY KEY, story_id INT NOT NULL REFERENCES stories(story_id),
 agent_name VARCHAR(100) NOT NULL, content TEXT NOT NULL, version INT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(), UNIQUE(story_id,version)
);
