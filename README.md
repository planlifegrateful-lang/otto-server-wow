# 🚀 OTTO SERVER × UGC Business OS

Otto is the automatic layer for your UGC content system.

**Goal:** script → video → ready for posting (hands-off)

## Your Stack
| Repo | Role |
|------|------|
| [Ugc-business--os](https://github.com/planlifegrateful-lang/Ugc-business--os) | Ad Script Engine |
| [ai-ugc](https://github.com/planlifegrateful-lang/ai-ugc) | Content Agent |
| [Planlife-agent0-openmanus](https://github.com/planlifegrateful-lang/Planlife-agent0-openmanus) | Video Pipeline |
| **otto-server-wow** | Automatic Controller |

## Quick Start (real server)
```bash
# Start video pipeline
cd Planlife-agent0-openmanus && bash OpenManus/start-native.sh

# Start Otto
python3 otto_controller.py
```

See `OTTO_UGC_README.md` for full details.
