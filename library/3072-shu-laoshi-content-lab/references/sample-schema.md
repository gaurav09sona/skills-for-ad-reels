# Sample Schema

Use this schema to collect 20-50 representative samples before drawing strong conclusions.

## Required Fields

For CSV, use these columns:

```csv
id,source_url,title,cover_text,transcript,likes,comments,shares,saves,published_at,tags,top_comments,user_notes
```

Field notes:

- `id`: stable short ID, such as `shu-001`.
- `source_url`: Douyin URL or copied share link.
- `title`: visible title or inferred topic.
- `cover_text`: cover or first-frame copy.
- `transcript`: subtitle,口播, or manually transcribed core text.
- `likes`, `comments`, `shares`, `saves`: numbers if available.
- `published_at`: date if visible.
- `tags`: comma-separated hashtags.
- `top_comments`: high-like comments or repeated audience reactions.
- `user_notes`: why the user saved this sample or what feels useful.

## JSONL Alternative

Each line can be one object:

```json
{"id":"shu-001","source_url":"","title":"","cover_text":"","transcript":"","likes":0,"comments":0,"shares":0,"saves":0,"published_at":"","tags":["文案","营销思维"],"top_comments":"","user_notes":""}
```

## Sampling Mix

Aim for:

- 10 high-engagement samples.
- 10 representative viewpoint samples.
- 10 commercial or conversion-oriented samples.
- Optional: 5 low-performing or confusing samples for contrast.

Avoid overfitting to one recent week unless the task is specifically about current trends.
