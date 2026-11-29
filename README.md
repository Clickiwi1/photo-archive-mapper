ф# Photo Archive Mapper v0.4.1

A local photo catalogue for Windows with AI-powered visual search, multi-drive indexing and virtual exhibition collections. Find photographs by their contents or a creative theme, even when their filenames contain no useful description.

The project includes a Python application with a local browser interface and an Agent Skill (`SKILL.md`). It does not modify original photographs or existing metadata.

**Version:** 0.4.1 · **Platform:** Windows · **Status:** working prototype; visual search is experimental.

## Features

- Recursively scan multiple folders and drives, one after another, and update the shared catalogue automatically.
- View indexed archives, photo counts, file sizes, scan dates and path availability.
- Search by image content using [SigLIP 2](https://huggingface.co/google/siglip2-base-patch16-224), or by filenames and extracted metadata.
- Restrict searches to a particular indexed folder or drive, or search the entire catalogue.
- Detect exact duplicates using SHA-256 and optionally exclude them from search results.
- Save selected photographs as virtual collections without copying or moving the originals.
- Search cached thumbnails and visual indexes when original drives are disconnected.
- Choose or relocate the catalogue storage folder without re-indexing, with transfer progress and confirmation.
- View database size, thumbnail size, total catalogue size and available storage space.
- Create daily database backups, export a complete catalogue ZIP, and restore or import a saved catalogue.
- Use native folder and file selection dialogs for catalogue management and backup operations.
- Switch between 12 interface languages; read plain-language tooltips on buttons.

## Installation on Windows

1. Install [Python 3.12 (64-bit)](https://www.python.org/downloads/) with the Windows `py` launcher and Tkinter (Tcl/Tk).
2. Download the release ZIP from [Releases](https://github.com/Clickiwi1/photo-archive-mapper/releases), if published, or download and extract the repository source.
3. Extract the files to a writable folder, for example `D:\PhotoArchiveMapper`.
4. For visual search and optional RAW/HEIF decoding, run `install-ai-windows.bat` once. This installs the additional Python packages and may require considerable download space.
5. Run `start-windows.bat`. It creates the Python environment if necessary and installs the basic dependencies. The browser opens at <http://127.0.0.1:8765> after the server responds.
6. Keep the command window open while using the application.

For filename and metadata search alone, step 4 may be skipped. Internet access is required for downloading dependencies and model weights. Once the AI model is cached, model loading uses local files.

## Quick start

At startup the application attempts to load the previously downloaded AI model automatically. On the first run, use button **1** if the model is not available. Wait until the model is ready before indexing for visual search.

Enter the full paths of the folders or drives you want to catalogue, one per line:

```text
D:\Photos
E:\Photography
F:\
```

Select button **3** to scan them. Start with a test folder containing 20–100 photos before scanning a large archive. The map and total count update as archives are processed. Then enter a search phrase, select a search mode and press button **5**.

### Main controls

Button labels below refer to the English workflow; the interface displays the chosen language.

| No. | Action | When to use it |
| --- | --- | --- |
| 1 | Download AI model | Download the model on the first run if it is not already available. Photos are not uploaded. |
| 2 | Retry loading from cache | Retry if automatic loading fails. No model download is requested. |
| 3 | Scan archives | Add the specified folders or drives, including subfolders, to the catalogue. |
| 4 | Update all archives | Rescan previously registered, accessible archives. Disconnected archives remain indexed. |
| 5 | Find | Search by content or filename/metadata, with the chosen scope and result limit. |
| 6 | Select all | Select all photographs currently displayed in the results. |
| 7 | Save selected | Enter a collection name and save the selected photographs as references. |
| 8 | Open collections | Show saved collections; select one to view its original file paths. |
| 9 | Change catalogue storage location | Copy the catalogue to a new folder and switch to it after restarting. |
| 10 | Save backup settings | Save the backup destination and daily database backup preference. |
| 11 | Create backup / export | Create a ZIP containing the database and cached thumbnails. |
| 12 | Restore / import | Restore a ZIP or SQLite backup into a new folder and restart. |

Buttons 1 and 2 are alternatives, not mandatory consecutive steps. Buttons 9–12 are optional maintenance actions. Hover over a button or use keyboard focus to read its tooltip. Temporarily unavailable actions have a dashed green border; the button background remains navy blue.

## Searching photographs

Choose visual search for queries such as:

| Search phrase | Intended subject |
| --- | --- |
| Birds flying against a cloudy sky | Birds, motion and weather |
| A cat sitting by a window | Animals and interiors |
| Geometry of light and shadow | Architecture, composition and lighting |
| Autumn colours in the city | Seasonal scenes |
| Solitude in an urban environment | Exhibition concepts and visual atmosphere |
| Traditional crafts and tools | Culture and objects |

The application ranks photographs by visual similarity to the text query. These are example queries, not guaranteed results. The similarity score is not a probability that an object is present. Review the selected photographs manually, especially for negative conditions such as “without people”, specific species or professions, and abstract exhibition themes.

Choose filename and metadata search when looking for known file names or recorded metadata. The search scope covers indexed photographs only; it does not scan new files automatically. If photographs were indexed without the AI model, rescan them with the model ready to create visual indexes.

## Catalogue map and archive history

The catalogue is cumulative: scanning another archive adds to the existing database. Previously registered folders are retained, with their last completed scan dates where available. Repeated scans reuse unchanged valid entries. Overlapping folders do not duplicate an identical file path in the overall count; separate copies at different paths are separate entries.

Drive availability is based on Windows drive letters and current paths, not physical device serial numbers. If a removable drive changes letter, the catalogue cannot automatically identify the new location. Do not reuse an old archive path for a different drive without checking it.

## Catalogue storage

The default catalogue directory is:

```text
%LOCALAPPDATA%\PhotoArchiveMapper\
```

| Item | Purpose |
| --- | --- |
| `archive.sqlite` | File paths, extracted metadata, visual vectors, archive history and collections |
| `thumbs/` | Cached JPEG thumbnails |
| `storage.json` | Storage and backup settings; remains in the default directory |
| `backups/` | Default location of daily database backups, unless changed |

The AI model uses the Hugging Face cache, separately from the catalogue. The original photographs remain in their original locations. The storage section displays sizes in automatically selected decimal KB, MB, GB or TB units. The total shown covers the database and thumbnails, not the model or backup files.

### Move the catalogue to another drive

1. In **Catalogue management**, use **Browse** next to the new catalogue path. Choose an existing parent folder; the application proposes a new subfolder. Alternatively enter a full path manually, such as `D:\PhotoArchiveMapper Catalogue`.
2. The destination catalogue folder must not already exist and must be separate from the current catalogue.
3. Press button **9** and wait for the progress indicator to reach 100% and the destination confirmation to appear. Do not close the programme during transfer.
4. Close the server and restart `start-windows.bat`. Check the displayed current catalogue path and search a few previously indexed photos.
5. Keep the original catalogue until you have verified the new one and made a backup. Never delete `storage.json` from the default directory when removing obsolete catalogue files.

The database is copied using SQLite's backup mechanism and checked for integrity. Thumbnails are copied, and the original catalogue is retained. If the configured destination drive is unavailable at startup, the programme stops rather than silently opening a new empty catalogue. **Open current folder** opens the active catalogue in Windows Explorer.

## Backup, export and restoration

The backup section is separate from catalogue relocation. Button 10 does not change the catalogue location.

| Contents | Daily SQLite backup | Full ZIP export |
| --- | --- | --- |
| Catalogue database, visual vectors and collections | Yes | Yes |
| Extracted metadata and scan history | Yes | Yes |
| Cached thumbnails | No | Yes |
| Original photographs | No | No |
| AI model weights | No | No |

Select a backup folder, preferably on another physical drive, using **Browse**. Enable or disable daily backups and press button **10**. When enabled, the programme checks at startup and every five minutes while running and creates one database backup per UTC day. Existing backups are not automatically deleted.

Press button **11** to create a full catalogue ZIP. To restore or transfer it to another computer, select the backup file using **Browse**, enter a new catalogue destination in the storage section, press button **12**, and restart after confirmation. Existing catalogues are not overwritten. SQLite-only restoration can reuse thumbnails from the active catalogue; missing thumbnails can require rescanning available originals.

Original file paths are preserved on import. If the receiving computer has different drive letters or folder paths, originals may appear unavailable. Automatic path remapping and catalogue merging are not implemented. Back up your original photographs separately.

## Interface languages

Select the language in the upper-right corner. The preference is retained in the browser for the local address.

English · Русский · Deutsch · Português (Portugal) · Français · Italiano · 简体中文 · العربية · Español · Türkçe · 日本語 · Polski.

The interface, standard messages and tooltips are localised. Arabic uses right-to-left text while retaining the left-to-right numbered workflow. Filenames, paths, collection names, source metadata and low-level diagnostic messages are not translated. Interface localisation does not guarantee equal AI search accuracy in every language.

## Supported formats and metadata

Recognised extensions: JPG/JPEG, PNG, TIFF, WEBP, BMP, GIF, HEIC/HEIF, CR2, CR3, NEF, ARW, RAF, ORF, RW2, DNG and PSD. Successful decoding depends on the installed libraries and the specific file. RAW and HEIF support requires optional dependencies. RAW EXIF extraction is not implemented in this version.

The application reads available metadata and stores extracted information in SQLite. It does not write to original photographs, existing EXIF/IPTC/XMP data or sidecar files. The catalogue is not a complete copy of every original metadata field.

## Privacy and safety

- Photo processing is local; the application does not upload photographs to an online AI service.
- The HTTP server binds to `127.0.0.1`. Do not expose its port to the internet or local network.
- Do not run the programme as administrator or change the source archive during scanning.
- Never publish your catalogue, thumbnails, backups, model cache, environment or logs to GitHub. They may contain private filenames, photographs or metadata.

## Troubleshooting

| Problem | Suggested action |
| --- | --- |
| The browser cannot open the application | Keep the server window open; inspect `startup.log` in the application folder. |
| The model is unavailable | Run `install-ai-windows.bat` if needed; retry with button 2 or explicitly download with button 1. |
| Visual search returns no useful results | Confirm the model is ready and rescan any photos indexed without it; try a simpler query. |
| The new catalogue path has not changed | Use button 9, wait for completion and restart. Button 10 only saves backup preferences. |
| The catalogue drive is disconnected | Reconnect it before starting the application. |
| The folder picker does not open | Check for a dialog behind other windows; verify Tkinter is installed, or type the full path manually. |
| Old interface remains after an update | Stop the previous server, replace programme files, restart and press Ctrl+F5 in the browser. |

## Current limitations

This release is a prototype, not a complete digital asset management system. Automatic object labels and detailed captions, comprehensive ExifTool integration, GPS maps, perceptual duplicate detection, XMP editing, advanced exhibition curation and print-quality filters are not implemented. Visual search uses text/image similarity rather than logical interpretation of queries. Large-archive performance, real-model retrieval quality and Windows native dialogs require further testing. CPU indexing can be slow; GPU acceleration requires a compatible PyTorch/CUDA installation. Dependencies use version ranges rather than a locked environment.

## Updating an existing installation

Stop the application and replace the programme files with the new release. Keep the existing `.venv` if compatible, and do not delete the active catalogue, `storage.json`, thumbnails or backups. Restart the application and refresh the browser. A full rescan is not normally required; newly indexed photos or missing visual vectors and thumbnails may require one.

## Development and Agent Skill

```bash
python -m pip install -r requirements.txt PyYAML
python scripts/validate.py
python -m unittest discover -s tests -v
```

The repository includes a GitHub Actions workflow for Windows and Linux. See [SKILL.md](SKILL.md) for the Agent Skill and [references/](references/) for the target architecture and safety requirements. Those design documents may describe planned functionality. See [CHANGELOG.md](CHANGELOG.md) for release history.

Agent Skills specification: <https://agentskills.io/specification>.

## Licence

No project licence has been selected yet. Third-party dependencies and model weights retain their respective upstream terms. Model weights are not included in the release ZIP.
