# 第三方元件 Third-party components

本專案以 [GNU AGPL v3](LICENSE) 授權。Windows 版另外包含下列元件。
This project is licensed under the [GNU AGPL v3](LICENSE). The Windows version also contains these components.

| Component | License |
| --- | --- |
| ONLYOFFICE Docs editors 9.3 (sdkjs, web-apps), © Ascensio System SIA, offline build and x2t WebAssembly from [ranuts/document](https://github.com/ranuts/document) at the commit pinned in [fetch_vendor.py](tools/fetch_vendor.py) | AGPL-3.0; source: [sdkjs](https://github.com/ONLYOFFICE/sdkjs), [web-apps](https://github.com/ONLYOFFICE/web-apps), [core](https://github.com/ONLYOFFICE/core) |
| draw.io 32.7.7, © JGraph | Apache-2.0 |
| Document fonts (Liberation, Carlito, Caladea, Noto, Open Sans, DejaVu, Ubuntu, GNU FreeFont, Lohit, Nanum, Takao, WenQuanYi, AR PL UKai and others) | The open-source license of each font (SIL OFL, Apache-2.0, GPL with font exception, Arphic and others) |
| Noto Sans TC | SIL OFL 1.1 |
| SheetJS Community Edition | Apache-2.0 |
| PptxGenJS, JSZip | MIT |
| Python 3.12 (includes OpenSSL 3 and libffi) | PSF-2.0; Apache-2.0 (OpenSSL); MIT (libffi) |
| MariaDB Server 10.11.18, official Windows build, run as a separate process | GPL-2.0 (`mariadb\COPYING`, `mariadb\THIRDPARTY`); [source code](https://archive.mariadb.org/mariadb-10.11.18/source/) |
| pywebview | BSD-3-Clause |
| Microsoft Edge WebView2 SDK libraries (shipped with pywebview) | BSD-3-Clause style, Microsoft |
| pythonnet, clr_loader, PyMySQL, bottle, proxy_tools | MIT |
| python-docx, python-pptx, openpyxl, et_xmlfile | MIT |
| lxml | BSD-3-Clause |
| anthropic (Claude API client), aiohttp, yarl, multidict, propcache, frozenlist, aiosignal, opentelemetry-api | Apache-2.0 |
| httpx2, httpcore2, idna, pycparser | BSD-3-Clause |
| pydantic, jiter, anyio, h11, sniffio, attrs, truststore, docstring_parser, annotated-types, typing-inspection, cffi | MIT |
| Pillow | MIT-CMU |
| certifi | MPL-2.0 |
| typing_extensions, aiohappyeyeballs | PSF-2.0 |
| setuptools, packaging | MIT; Apache-2.0 OR BSD-2-Clause |
| PyInstaller bootloader | GPL-2.0-or-later with an exception that allows any license for the packaged program |
| Inno Setup runtime (installer only) | Inno Setup License |
| Microsoft Visual C++ runtime | Microsoft redistributable (system library) |

Changes made to the editors by this project are in [fetch_vendor.py](tools/fetch_vendor.py), [locale_fill.py](tools/locale_fill.py) and [font_fill.py](tools/font_fill.py).

Microsoft, Office, Word, Excel, PowerPoint, Visio and Windows are trademarks of Microsoft. ONLYOFFICE is a trademark of Ascensio System SIA. This project is not affiliated with or endorsed by them.
