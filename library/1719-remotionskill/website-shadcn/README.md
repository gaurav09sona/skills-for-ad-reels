# Domain locks — do not cross-deploy

| Folder | Vercel project | Domain | Deploy script |
|--------|----------------|--------|---------------|
| `website/` | `videoskill` | **videoskill.ideatr.dev** | `./deploy-videoskill.sh` |
| `website-shadcn/` | `shadcnvids` | **shadcnvids.ideatr.dev** | `./deploy-shadcnvids.sh` |

Never run raw `vercel --prod` from the repo root. Each site has its own folder and locked alias script.
