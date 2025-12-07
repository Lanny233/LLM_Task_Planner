import json
import os


def read_json(path: str, encoding="utf-8"):
    """
    Read a .json file and return the parsed content.
    
    Args:
        path (str): Path to the JSON file.
        encoding (str): File encoding format.
    
    Returns:
        dict or list: Parsed JSON content.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"[read_json] File not found: {path}")

    with open(path, "r", encoding=encoding) as f:
        return json.load(f)


def write_json(data, path: str, ensure_ascii=False, indent=4, encoding="utf-8"):
    """
    Write Python dict/list to a .json file.

    Args:
        data (dict or list): JSON content.
        path (str): Save path.
        ensure_ascii (bool): Keep unicode chars or escape.
        indent (int): Pretty format settings.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "w", encoding=encoding) as f:
        json.dump(data, f, ensure_ascii=ensure_ascii, indent=indent)
