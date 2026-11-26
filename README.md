# Linux File Permission Manager

A Python-based application that demonstrates Linux-style file permission management through a browser-based graphical interface.

## About the Project

The Linux File Permission Manager allows users to upload or select files, view their current permissions, and modify Read, Write and Execute permissions for Owner, Group and Others.

## Features

- Upload and select files
- View current file permissions
- Modify Read, Write and Execute permissions
- Numeric and symbolic permission preview
- Apply permissions using Python's `os.chmod()`
- Reset permissions to 644
- View file metadata
- Permission explanation for Owner, Group and Others

## Technologies Used

- Python
- HTML
- CSS
- JavaScript

## Python Modules

- os
- stat
- pathlib
- http.server
- json
- urllib.parse
- time

## How to Run

1. Install Python 3.
2. Download or clone this repository.
3. Open Terminal in the project folder.
4. Run:

```bash
python3 main.py
```

5. Open the following address in your browser:

`http://127.0.0.1:8000`

## Permission Reference

| Permission | Value |
|---|---:|
| Read | 4 |
| Write | 2 |
| Execute | 1 |

Example: `644` means Owner can read and write, while Group and Others can only read.

## Platform and Testing

Developed and tested on macOS using POSIX-style file permissions. Linux compatibility has not yet been independently tested.

## Academic Project

Developed as an Operating Systems academic project.
