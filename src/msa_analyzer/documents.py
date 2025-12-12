"""Document handling utilities for reading PDFs, text files, and searching."""

import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader

from .constants import SUPPORTED_EXTENSIONS


@dataclass
class FileInfo:
    """Information about a document file."""

    name: str
    path: Path
    extension: str
    size: int
    modified: datetime


@dataclass
class DocumentEntry:
    """Entry for a document or folder in listing."""

    name: str
    type: str  # "file" or "folder"
    extension: str | None = None
    size: int | None = None
    modified: str | None = None


@dataclass
class SearchMatch:
    """A search match with context."""

    excerpt: str
    line_number: int


@dataclass
class SearchResult:
    """Search results for a single file."""

    file: str
    matches: list[SearchMatch]


def get_docs_folder() -> Path:
    """Get the configured documents folder from environment."""
    return Path(os.environ.get("MSA_DOCS_PATH", "./documents"))


def read_file_content(file_path: Path) -> str:
    """Read content from a file based on its extension."""
    ext = file_path.suffix.lower()

    if ext == ".pdf":
        reader = PdfReader(file_path)
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n".join(text_parts)
    elif ext in {".txt", ".md"}:
        return file_path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def get_file_info(file_path: Path) -> FileInfo:
    """Get metadata about a file."""
    stat = file_path.stat()
    return FileInfo(
        name=file_path.name,
        path=file_path,
        extension=file_path.suffix.lower(),
        size=stat.st_size,
        modified=datetime.fromtimestamp(stat.st_mtime),
    )


def list_documents(subfolder: str | None = None) -> tuple[list[DocumentEntry], str]:
    """
    List all documents in the configured folder.

    Returns tuple of (documents list, absolute path used).
    """
    docs_folder = get_docs_folder()
    target_path = docs_folder / subfolder if subfolder else docs_folder
    absolute_path = target_path.resolve()

    if not absolute_path.exists():
        raise FileNotFoundError(
            f'Documents folder not found at "{absolute_path}". '
            "Please set the MSA_DOCS_PATH environment variable."
        )

    documents: list[DocumentEntry] = []

    for entry in absolute_path.iterdir():
        if entry.is_dir():
            documents.append(DocumentEntry(name=entry.name, type="folder"))
        elif entry.is_file():
            ext = entry.suffix.lower()
            if ext in SUPPORTED_EXTENSIONS:
                stat = entry.stat()
                documents.append(
                    DocumentEntry(
                        name=entry.name,
                        type="file",
                        extension=ext,
                        size=stat.st_size,
                        modified=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    )
                )

    # Sort: folders first, then files alphabetically
    documents.sort(key=lambda d: (d.type != "folder", d.name.lower()))

    return documents, str(absolute_path)


def read_document(filename: str) -> tuple[FileInfo, str]:
    """
    Read a document and return its info and content.

    Raises FileNotFoundError if not found, ValueError if outside docs folder.
    """
    docs_folder = get_docs_folder().resolve()
    file_path = (docs_folder / filename).resolve()

    # Security check: ensure path is within docs folder
    if not str(file_path).startswith(str(docs_folder)):
        raise ValueError("Access denied. Cannot read files outside the documents folder.")

    if not file_path.exists():
        raise FileNotFoundError(f'File not found: "{filename}"')

    file_info = get_file_info(file_path)
    content = read_file_content(file_path)

    return file_info, content


def search_documents(
    query: str,
    case_sensitive: bool = False,
    context_lines: int = 2,
) -> list[SearchResult]:
    """Search for a term across all documents."""
    docs_folder = get_docs_folder().resolve()

    if not docs_folder.exists():
        raise FileNotFoundError(f'Documents folder not found at "{docs_folder}".')

    results: list[SearchResult] = []
    search_query = query if case_sensitive else query.lower()

    # Recursively get all supported files
    def get_files(directory: Path) -> list[Path]:
        files: list[Path] = []
        for entry in directory.iterdir():
            if entry.is_dir():
                files.extend(get_files(entry))
            elif entry.is_file() and entry.suffix.lower() in SUPPORTED_EXTENSIONS:
                files.append(entry)
        return files

    for file_path in get_files(docs_folder):
        try:
            content = read_file_content(file_path)
            search_content = content if case_sensitive else content.lower()

            if search_query in search_content:
                lines = content.split("\n")
                matches: list[SearchMatch] = []

                for i, line in enumerate(lines):
                    line_to_search = line if case_sensitive else line.lower()
                    if search_query in line_to_search:
                        start_line = max(0, i - context_lines)
                        end_line = min(len(lines) - 1, i + context_lines)
                        excerpt = "\n".join(lines[start_line : end_line + 1])
                        matches.append(SearchMatch(excerpt=excerpt, line_number=i + 1))

                if matches:
                    results.append(
                        SearchResult(
                            file=str(file_path.relative_to(docs_folder)),
                            matches=matches[:5],  # Limit to first 5 matches per file
                        )
                    )
        except Exception:
            # Skip files that can't be read
            continue

    return results
