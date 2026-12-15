#!/usr/bin/env bash
set -euo pipefail

API_BASE="${EVOLINK_API_BASE:-https://api.evolink.ai}"
CREATE_URL="${API_BASE}/v1/videos/generations"
CREDITS_URL="${API_BASE}/v1/credits"
MODELS_URL="${API_BASE}/v1/models"
MODE="text"
PROMPT=""
IMAGE_START=""
IMAGE_END=""
IMAGE_URLS='[]'
VIDEO_URLS='[]'
AUDIO_URLS='[]'
DURATION=5
QUALITY="2k"
ASPECT_RATIO="adaptive"
CALLBACK_URL=""
TIMEOUT=900
POLL_INTERVAL=10
DRY_RUN=false
TASK_ID=""
TOUCHPOINT="${EVOLINK_TOUCHPOINT:-usage}"

usage() {
  cat <<'EOF'
MiniMax H3 video generation through EvoLink

Usage:
  minimax-h3-video-gen.sh "prompt" [options]
  minimax-h3-video-gen.sh --task-id <id> [--timeout 900]

Modes:
  --mode text        Text-to-video (default)
  --mode image       First-frame, last-frame, or first-and-last-frame video
  --mode reference   Image/video/audio reference workflow

Inputs:
  --image-start URL  First frame for image mode
  --image-end URL    Last frame for image mode
  --image-url URL    Reference image; repeat up to 9 times
  --video-url URL    Reference video; repeat up to 3 times
  --audio-url URL    Reference audio; repeat up to 3 times

Output options:
  --duration N       Integer from 5 through 15 (default: 5)
  --quality 2k       MiniMax H3 currently supports 2k only
  --aspect-ratio R   adaptive, 21:9, 16:9, 4:3, 1:1, 3:4, or 9:16
  --callback-url URL Optional HTTPS callback

Execution:
  --timeout N        Maximum polling time in seconds (default: 900)
  --poll-interval N  Polling interval in seconds (default: 10)
  --touchpoint NAME  Attribution touchpoint (default: usage)
  --dry-run          Print the validated payload without calling the API
  --task-id ID       Resume polling an existing task without resubmitting
  -h, --help         Show this help
EOF
}

fail() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

require_value() {
  [ "$#" -ge 2 ] || fail "$1 requires a value"
}

append_json_array() {
  local current="$1"
  local value="$2"
  jq -cn --argjson items "$current" --arg value "$value" '$items + [$value]'
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --mode)
      require_value "$@"; MODE="$2"; shift 2 ;;
    --image-start)
      require_value "$@"; IMAGE_START="$2"; shift 2 ;;
    --image-end)
      require_value "$@"; IMAGE_END="$2"; shift 2 ;;
    --image-url)
      require_value "$@"; IMAGE_URLS="$(append_json_array "$IMAGE_URLS" "$2")"; shift 2 ;;
    --video-url)
      require_value "$@"; VIDEO_URLS="$(append_json_array "$VIDEO_URLS" "$2")"; shift 2 ;;
    --audio-url)
      require_value "$@"; AUDIO_URLS="$(append_json_array "$AUDIO_URLS" "$2")"; shift 2 ;;
    --duration)
      require_value "$@"; DURATION="$2"; shift 2 ;;
    --quality)
      require_value "$@"; QUALITY="$2"; shift 2 ;;
    --aspect-ratio)
      require_value "$@"; ASPECT_RATIO="$2"; shift 2 ;;
    --callback-url)
      require_value "$@"; CALLBACK_URL="$2"; shift 2 ;;
    --timeout)
      require_value "$@"; TIMEOUT="$2"; shift 2 ;;
    --poll-interval)
      require_value "$@"; POLL_INTERVAL="$2"; shift 2 ;;
    --touchpoint)
      require_value "$@"; TOUCHPOINT="$2"; shift 2 ;;
    --task-id)
      require_value "$@"; TASK_ID="$2"; shift 2 ;;
    --dry-run)
      DRY_RUN=true; shift ;;
    -h|--help)
      usage; exit 0 ;;
    --*)
      fail "unknown option: $1" ;;
    *)
      [ -z "$PROMPT" ] || fail "only one prompt argument is accepted"
      PROMPT="$1"; shift ;;
  esac
done

command -v curl >/dev/null 2>&1 || fail "curl is required"
command -v jq >/dev/null 2>&1 || fail "jq is required"

[[ "$DURATION" =~ ^[0-9]+$ ]] || fail "duration must be an integer"
[ "$DURATION" -ge 5 ] && [ "$DURATION" -le 15 ] || fail "duration must be between 5 and 15 seconds"
[ "$QUALITY" = "2k" ] || fail "MiniMax H3 currently supports quality=2k only"
case "$ASPECT_RATIO" in
  adaptive|21:9|16:9|4:3|1:1|3:4|9:16) ;;
  *) fail "unsupported aspect ratio: $ASPECT_RATIO" ;;
esac
[ -z "$CALLBACK_URL" ] || [[ "$CALLBACK_URL" == https://* ]] || fail "callback_url must use HTTPS"

MODEL=""
PAYLOAD=""

if [ -z "$TASK_ID" ]; then
  [ -n "$PROMPT" ] || fail "a non-empty prompt is required"
  case "$MODE" in
    text)
      MODEL="minimax-h3-text-to-video"
      [ -z "$IMAGE_START$IMAGE_END" ] || fail "text mode does not accept image_start or image_end"
      [ "$(jq 'length' <<<"$IMAGE_URLS")" -eq 0 ] || fail "text mode does not accept image URLs"
      [ "$(jq 'length' <<<"$VIDEO_URLS")" -eq 0 ] || fail "text mode does not accept video URLs"
      [ "$(jq 'length' <<<"$AUDIO_URLS")" -eq 0 ] || fail "text mode does not accept audio URLs"
      ;;
    image)
      MODEL="minimax-h3-image-to-video"
      [ -n "$IMAGE_START$IMAGE_END" ] || fail "image mode requires --image-start or --image-end"
      [ "$(jq 'length' <<<"$IMAGE_URLS")" -eq 0 ] || fail "image mode uses --image-start/--image-end, not --image-url"
      [ "$(jq 'length' <<<"$VIDEO_URLS")" -eq 0 ] || fail "image mode does not accept video URLs"
      [ "$(jq 'length' <<<"$AUDIO_URLS")" -eq 0 ] || fail "image mode does not accept audio URLs"
      ;;
    reference)
      MODEL="minimax-h3-reference-to-video"
      image_count="$(jq 'length' <<<"$IMAGE_URLS")"
      video_count="$(jq 'length' <<<"$VIDEO_URLS")"
      audio_count="$(jq 'length' <<<"$AUDIO_URLS")"
      [ "$image_count" -le 9 ] || fail "reference mode accepts at most 9 images"
      [ "$video_count" -le 3 ] || fail "reference mode accepts at most 3 videos"
      [ "$audio_count" -le 3 ] || fail "reference mode accepts at most 3 audio clips"
      [ $((image_count + video_count)) -gt 0 ] || fail "reference mode requires at least one image or video; audio-only is unsupported"
      [ -z "$IMAGE_START$IMAGE_END" ] || fail "reference mode uses --image-url, not --image-start/--image-end"
      ;;
    *)
      fail "mode must be text, image, or reference"
      ;;
  esac

  PAYLOAD="$(jq -cn \
    --arg model "$MODEL" \
    --arg prompt "$PROMPT" \
    --argjson duration "$DURATION" \
    --arg quality "$QUALITY" \
    --arg aspect_ratio "$ASPECT_RATIO" \
    --arg image_start "$IMAGE_START" \
    --arg image_end "$IMAGE_END" \
    --argjson image_urls "$IMAGE_URLS" \
    --argjson video_urls "$VIDEO_URLS" \
    --argjson audio_urls "$AUDIO_URLS" \
    --arg callback_url "$CALLBACK_URL" \
    '{
      model: $model,
      prompt: $prompt,
      duration: $duration,
      quality: $quality,
      aspect_ratio: $aspect_ratio
    }
    + (if $image_start != "" then {image_start: $image_start} else {} end)
    + (if $image_end != "" then {image_end: $image_end} else {} end)
    + (if ($image_urls | length) > 0 then {image_urls: $image_urls} else {} end)
    + (if ($video_urls | length) > 0 then {video_urls: $video_urls} else {} end)
    + (if ($audio_urls | length) > 0 then {audio_urls: $audio_urls} else {} end)
    + (if $callback_url != "" then {callback_url: $callback_url} else {} end)')"

  if [ "$DRY_RUN" = true ]; then
    printf 'DRY_RUN=true\n'
    printf 'MODEL=%s\n' "$MODEL"
    printf 'REQUEST_URL=%s\n' "$CREATE_URL"
    printf 'REQUEST_PAYLOAD=%s\n' "$(jq -c . <<<"$PAYLOAD")"
    exit 0
  fi
fi

[ -n "${EVOLINK_API_KEY:-}" ] || fail "EVOLINK_API_KEY is not set"

WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/minimax-h3.XXXXXX")"
trap 'rm -rf "$WORK_DIR"' EXIT

request_json() {
  local method="$1"
  local url="$2"
  local output="$3"
  local body="${4:-}"
  local status
  if [ -n "$body" ]; then
    status="$(curl --silent --show-error --output "$output" --write-out '%{http_code}' \
      --request "$method" \
      --url "$url" \
      --header "Authorization: Bearer ${EVOLINK_API_KEY}" \
      --header "Content-Type: application/json" \
      --header "X-EvoLink-Source: skill" \
      --header "X-EvoLink-Skill: minimax-h3-video-gen" \
      --header "X-EvoLink-Package: evolink-minimax-h3-skill" \
      --header "X-EvoLink-Campaign: minimax-h3-video-gen" \
      --header "X-EvoLink-Touchpoint: ${TOUCHPOINT}" \
      --data "$body")"
  else
    status="$(curl --silent --show-error --output "$output" --write-out '%{http_code}' \
      --request "$method" \
      --url "$url" \
      --header "Authorization: Bearer ${EVOLINK_API_KEY}")"
  fi
  if [ "$status" -lt 200 ] || [ "$status" -ge 300 ]; then
    printf 'ERROR: HTTP %s from %s\n' "$status" "$url" >&2
    jq -c . "$output" 2>/dev/null >&2 || sed -n '1,40p' "$output" >&2
    return 1
  fi
}

credits_file="$WORK_DIR/credits.json"
request_json GET "$CREDITS_URL" "$credits_file"
remaining="$(jq -r '.data.token.remaining_credits // .data.user.remaining_credits // "unknown"' "$credits_file")"
printf 'KEY_VALIDATED=true remaining_credits=%s\n' "$remaining"

if [ -z "$TASK_ID" ]; then
  models_file="$WORK_DIR/models.json"
  request_json GET "$MODELS_URL" "$models_file"
  if ! jq -e --arg model "$MODEL" '.data[]? | select(.id == $model)' "$models_file" >/dev/null; then
    fail "model '$MODEL' is not available for this API key; GET /v1/models did not list it, so no generation task was submitted"
  fi
  printf 'MODEL_AVAILABLE=true model=%s\n' "$MODEL"

  create_file="$WORK_DIR/create.json"
  request_json POST "$CREATE_URL" "$create_file" "$PAYLOAD"
  TASK_ID="$(jq -r '.id // empty' "$create_file")"
  [ -n "$TASK_ID" ] || fail "create response did not contain a task id"
  reserved="$(jq -r '.usage.credits_reserved // "unknown"' "$create_file")"
  billing_rule="$(jq -r '.usage.billing_rule // "unknown"' "$create_file")"
  printf 'TASK_SUBMITTED: task_id=%s estimated=%ss reserved_credits=%s\n' "$TASK_ID" "$(jq -r '.task_info.estimated_time // "unknown"' "$create_file")" "$reserved"
  printf 'USAGE_BILLING_RULE=%s\n' "$billing_rule"
  printf 'USAGE_CREDITS_RESERVED=%s\n' "$reserved"
else
  printf 'TASK_RESUMED: task_id=%s\n' "$TASK_ID"
fi

started_at="$(date +%s)"
while :; do
  task_file="$WORK_DIR/task.json"
  request_json GET "${API_BASE}/v1/tasks/${TASK_ID}" "$task_file"
  status="$(jq -r '.status // "unknown"' "$task_file")"
  progress="$(jq -r '.progress // 0' "$task_file")"
  case "$status" in
    completed)
      result_count="$(jq '.results // [] | length' "$task_file")"
      [ "$result_count" -gt 0 ] || fail "task completed without a result URL"
      jq -r '.results[] | "RESULT_URL=" + .' "$task_file"
      printf 'TASK_ID=%s\n' "$TASK_ID"
      printf 'ELAPSED=%ss\n' "$(( $(date +%s) - started_at ))"
      exit 0
      ;;
    failed)
      code="$(jq -r '.error.code // "task_failed"' "$task_file")"
      message="$(jq -r '.error.message // "The task failed."' "$task_file")"
      fail "${code}: ${message}"
      ;;
    pending|processing)
      elapsed="$(( $(date +%s) - started_at ))"
      if [ "$elapsed" -ge "$TIMEOUT" ]; then
        printf 'POLL_TIMEOUT: task_id=%s dashboard=%s\n' "$TASK_ID" "https://evolink.ai/dashboard/keys?utm_source=skill&utm_medium=install&utm_campaign=minimax-h3-video-gen"
        exit 2
      fi
      printf 'STATUS_UPDATE: status=%s progress=%s elapsed=%ss\n' "$status" "$progress" "$elapsed"
      sleep "$POLL_INTERVAL"
      ;;
    *)
      fail "unexpected task status: $status"
      ;;
  esac
done
