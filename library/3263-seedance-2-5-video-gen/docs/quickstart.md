# Seedance 2.5 Quickstart

The official EvoLink pages currently mark all Seedance 2.5 routes unavailable, so start with a zero-credit dry run:

```bash
./scripts/seedance-2-5-video-gen.sh \
  "A paper airplane crosses a sunlit studio and lands on a desk; smooth tracking pan; quiet ambience" \
  --mode text --duration 5 --aspect-ratio 16:9 --dry-run
```

When the route is live, validate the key without generating, check availability, then remove `--dry-run`:

```bash
export EVOLINK_API_KEY="your_key_here"
./scripts/seedance-2-5-video-gen.sh --validate-key
./scripts/seedance-2-5-video-gen.sh --check-availability
./scripts/seedance-2-5-video-gen.sh "A paper airplane crosses a sunlit studio and lands on a desk" --mode text --duration 5
```

The script creates `POST /v1/videos/generations`, polls `GET /v1/tasks/{task_id}`, prints each final `RESULT_URL`, and stops on failed status or timeout
