"""Katalog paczek WWMPL i odwzorowanie jego wersji na manifest instalatora."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

import requests

from .core import EDITIONS, GITHUB_USER, HEX, RAW_URL, REPO_NAME, Manifest, OperationError, expected_names


RELEASE_URL = f"https://github.com/{GITHUB_USER}/{REPO_NAME}/releases/download/"
RAW_PATH = re.compile(r"files/build-[0-9]+/podstawowa-en")
TAG = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]{0,79}")
ARCHIVES = {"basic": "Podstawowa", "extended": "Rozszerzona"}


@dataclass(frozen=True)
class Archive:
    url: str
    sha256: str
    size: int


@dataclass(frozen=True)
class Package:
    manifest: Manifest
    names: dict
    sizes: dict
    raw_url: Optional[str] = None
    archive: Optional[Archive] = None


class WwmplFeed:
    def __init__(self, base: str = RAW_URL, releases: str = RELEASE_URL):
        self.base = base.rstrip("/") + "/"
        self.releases = releases.rstrip("/") + "/"

    def fetch(self, variant: str, language: str, session=requests, timeout: float = 15) -> Package:
        try:
            response = session.get(self.base + "files/editions.json", timeout=timeout)
            response.raise_for_status()
            return self._package(response.json(), variant, language)
        except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError) as error:
            raise OperationError(f"Nie udało się odczytać katalogu paczek WWMPL: {error}") from error

    def version(self, variant: str, language: str) -> Optional[str]:
        try:
            return self.fetch(variant, language, timeout=5).manifest.version
        except OperationError:
            return None

    def _package(self, catalog: dict, variant: str, language: str) -> Package:
        edition = EDITIONS[variant]
        payload = catalog["editions"][edition]
        raw = edition == "basic" and language == "en" and "en" in payload
        if raw:
            payload = payload["en"]
        if payload["edition"] != edition:
            raise ValueError("Niezgodny wariant tłumaczenia.")

        english = expected_names("en")
        targets = expected_names(language)
        kinds = ("main", "small", "diff")
        if set(payload["files"]) != {english[kind] for kind in kinds}:
            raise ValueError("Nieprawidłowa lista plików paczki.")
        files, sizes, names = {}, {}, {}
        for kind in kinds:
            name, source = targets[kind], english[kind]
            spec = payload["files"][source]
            size = spec["size"]
            if type(size) is not int or size <= 0:
                raise ValueError(f"Nieprawidłowy rozmiar pliku {source}.")
            original = spec["original"] if language == "en" else payload["de"][name]
            files[name] = {"sha256": spec["sha256"], "original": original}
            sizes[name], names[name] = size, source

        raw_url, archive = None, None
        if raw:
            path = payload["rawPath"]
            legacy = payload["legacyDiffOriginal"]
            if not RAW_PATH.fullmatch(path) or not HEX.fullmatch(legacy):
                raise ValueError("Nieprawidłowe dane podstawowej paczki EN.")
            main, diff = english["main"], english["diff"]
            parts = payload["files"][main]["parts"]
            if parts != [main + ".001", main + ".002"]:
                raise ValueError("Nieprawidłowa kolejność części pliku głównego EN.")
            files[main]["parts"] = parts
            files[diff].update(alternateOriginal=legacy, packageOriginal=files[diff]["original"])
            raw_url = self.base + path + "/"
        else:
            info = payload["archive"]
            tag, digest, size = info["tag"], info["sha256"], info["size"]
            if not TAG.fullmatch(tag) or not HEX.fullmatch(digest) or type(size) is not int or size <= 0:
                raise ValueError("Nieprawidłowe dane archiwum.")
            url = f"{self.releases}{tag}/WWMPL-2.4-{ARCHIVES[edition]}-pliki-gry.zip"
            archive = Archive(url, digest, size)
        manifest = Manifest.parse(
            {"version": payload["version"], "variant": variant, "languages": {language: {"files": files}}},
            language,
        )
        return Package(manifest, names, sizes, raw_url, archive)
