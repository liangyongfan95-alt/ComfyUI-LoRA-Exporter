
# ComfyUI-LoRA-Exporter

A tiny ComfyUI **server-side web UI** to **list and download LoRA files** from the server to your local machine — without shell/FS access.

> Works even if you can only access the *ComfyUI front-end*. After installing, open:
>
> **`http://<your-server>:8188/loradl/ui`**  
> (Replace host/port accordingly.)

---

## Features
- Lists LoRA files from all ComfyUI LoRA search paths (`folder_paths.get_folder_paths("loras")`).
- One-click **download to your local computer** (via browser) — serves files with `Content-Disposition: attachment`.
- Simple, zero-dependency server-side UI (no need to patch the ComfyUI frontend).
- Filename-only selection with strict path traversal protection.
- Supports common LoRA file types: `.safetensors`, `.pt`, `.ckpt`, `.bin`, `.gguf` (configurable in code).

## Install (via ComfyUI Manager)
1. Open **ComfyUI Manager** → **Custom Nodes** → **Install from URL**.
2. Paste this repo URL (your GitHub link once uploaded).
3. Click **Install**, then **Restart ComfyUI**.

> Alternatively, you can manually place this folder under `ComfyUI/custom_nodes/` and restart.

## Usage
- Visit: **`http://<server>:8188/loradl/ui`**
- Use the search box or paging controls to locate LoRA files.
- Click **Download** to save the file to your local computer.

## Notes
- This tool only **reads** files. It does **not modify or delete** anything.
- It only allows downloading files that live within paths returned by `folder_paths.get_folder_paths("loras")`.
- If you have very large model folders, initial listing may take a few seconds.

## Uninstall
- Remove the folder `ComfyUI-LoRA-Exporter` from `custom_nodes/` (or via ComfyUI Manager) and restart.

## License
[MIT](./LICENSE)

---

© 2025-11-10 — Minimal utility for LoRA retrieval in restricted environments.
