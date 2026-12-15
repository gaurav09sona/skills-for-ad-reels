# Video Caption Polish - Usage Examples

## Basic Usage

### User Request
```
Please generate and polish captions for my-video.mp4
```

### Expected Workflow
1. Claude runs: `whisper my-video.mp4 --model medium --language en --output_format srt`
2. Waits for completion (monitors output)
3. Reads generated `my-video.srt`
4. Reviews for errors
5. Writes `my-video-polished.srt`
6. Reports changes and asks for review
7. **User reviews and approves**
8. Claude runs ffmpeg to embed subtitles
9. Outputs `my-video-subtitled.mp4`
10. Generates LinkedIn post/tweet and thumbnail caption

### Example Output Summary
```
Generated captions and polished SRT file: my-video-polished.srt

Changes made (12 corrections):
- Fixed 5 homophones (their→there, your→you're)
- Corrected 3 proper nouns (john→John, microsoft→Microsoft)
- Fixed 2 technical terms (API→API, kubernetes→Kubernetes)
- Added 2 missing punctuation marks

Please review my-video-polished.srt and let me know if you approve.
```

### After User Approval
```
[User: "Looks good, proceed"]

Embedding subtitles into video...
✓ Created: my-video-subtitled.mp4

Subtitles successfully embedded. Original video and SRT files preserved.

---
Social Media Content:

LinkedIn Post/Tweet:
"Ever wonder why your API calls fail silently? Here's the one debugging technique that saved me hours of frustration."

Thumbnail Caption:
"I wasted 6 hours on this"
```

## Common Transcription Error Patterns

### Homophones
```
Before: "Your going to there office for they're meeting"
After:  "You're going to their office for their meeting"
```

### Proper Nouns
```
Before: "john smith from microsoft presented at aws summit"
After:  "John Smith from Microsoft presented at AWS Summit"
```

### Technical Terms
```
Before: "We use react and type script with next j s"
After:  "We use React and TypeScript with Next.js"
```

### Numbers and Dates
```
Before: "On January one twenty twenty four at three p m"
After:  "On January 1, 2024 at 3 PM"
```

### Punctuation
```
Before: "Why did you do that I don't understand"
After:  "Why did you do that? I don't understand."
```

## Advanced Usage

### Complete End-to-End Example
```
User: Generate captions for tutorial.mp4

Claude: [Runs whisper command...]
        [Generates tutorial-polished.srt]

        Changes made (8 corrections):
        - Fixed 3 technical terms
        - Corrected 2 proper nouns
        - Fixed 3 homophones

        Please review tutorial-polished.srt and approve.

User: Looks great!

Claude: [Runs: ffmpeg -i tutorial.mp4 -vf subtitles=tutorial-polished.srt tutorial-subtitled.mp4]

        ✓ Created: tutorial-subtitled.mp4
        Subtitles embedded successfully.

        ---
        Social Media Content:

        LinkedIn Post/Tweet:
        "Build a full-stack app in 20 minutes? Here's how TypeScript and
        Next.js make it possible. No boilerplate needed."

        Thumbnail Caption:
        "This took me 20 minutes"
```

### With Specific Output Location
```
Generate captions for interview.mp4 and save polished version to /captions/final.srt
```

### Review Uncertain Corrections
```
Polished SRT: presentation-polished.srt

Uncertain corrections flagged for review:
- Line 42: "sequel" vs "SQL" (kept as "SQL" based on context)
- Line 89: "lead" vs "led" (changed to "led" based on past tense)
```

## Social Media Content Examples

### Technical Tutorial Video
```
LinkedIn Post/Tweet:
"Stop writing boilerplate code. Here's the pattern that cut my setup time from 2 hours to 5 minutes."

Thumbnail Caption:
"I cut setup from 2 hours to 5 minutes"
```

### Interview/Discussion Video
```
LinkedIn Post/Tweet:
"The hardest lesson about scaling startups? It's not what you think. Insights from someone who's built 3 unicorns."

Thumbnail Caption:
"We almost went bankrupt twice"
```

### Problem-Solution Video
```
LinkedIn Post/Tweet:
"Your database is slow because of this one mistake. Here's how to fix it in under 10 lines of code."

Thumbnail Caption:
"This one line made queries 10x faster"
```

### Educational Content
```
LinkedIn Post/Tweet:
"Machine learning doesn't have to be complicated. Watch me build a recommendation engine with zero math."

Thumbnail Caption:
"I built this with zero math"
```

## FFmpeg Command Details

The skill uses this ffmpeg command to embed subtitles:
```bash
ffmpeg -i <video-file> -vf subtitles=<polished-srt-file> <output-file>
```

This burns subtitles permanently into the video. For external subtitle files that can be toggled on/off, use your video player's subtitle feature instead.
