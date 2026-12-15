# Prepare media inputs

Use a direct HTTPS URL that Orchestor can fetch. Check the content type, file size, dimensions or duration, and the chosen model's limits. A local path, a sign-in page, or a social post URL does not provide media bytes to the model. Use a signed read URL with enough time left for the job to fetch it. Share a private asset only when the user has authorized its use.

## Upload a local generation input

1. Measure the file's exact byte size and identify its MIME type. Use `orc files upload-url create --content-type image/png --size-bytes 204800 --filename input.png --json`, substituting the actual values. The response contains `upload_url`, `upload_method`, `upload_headers`, `public_url`, and `media_id`.
2. Within 15 minutes, PUT the original bytes to the returned `upload_url`, with every header in `upload_headers` unchanged. This is a transfer to the signed storage URL. Keep the URL private and send no Orchestor credentials with the PUT. Check that the transfer succeeds.
3. For `kind: media`, pass `public_url` to the command's URL input, such as `--image-urls`, `--video-url` or `--audio-url`. Use `media_id` only in an input that accepts media IDs. The signed read URL is valid for seven days. The upload endpoint accepts up to 2 GiB, and the model may impose a lower limit.

For a workspace file record, use `orc files create` with the correct purpose, filename, MIME type, and byte size. Then pass the returned file ID to `orc files content update` with `--file` to upload the bytes. This is the separate workspace file registration path. Use the signed upload flow above to obtain a generation input URL.

```bash
orc files create --purpose document --filename notes.txt --mime-type text/plain --byte-size 12 --json
orc files content update FILE_ID --file ./notes.txt --json
```

## Import media from a URL

Use `orc media-imports create --url SOURCE_URL --json` for a supported public social page. Keep the returned `media_import_id` and call `orc media-imports get IMPORT_ID --json` to track it. Once ready, use the returned media URL. If the site blocks the import or requires sign-in, ask the user for a direct HTTPS media URL or a local file they have permission to use.
