# Domain locks — do not cross-deploy

| Folder | Vercel project | Domain | Deploy script |
|--------|----------------|--------|---------------|
| `website/` | `videoskill` | **videoskill.ideatr.dev** | `./deploy-videoskill.sh` |
| `website-shadcn/` | `shadcnvids` | **shadcnvids.ideatr.dev** | `../website-shadcn/deploy-shadcnvids.sh` |

Never run raw `vercel --prod` from this folder without the deploy script.
