"""
Central place for all settings.
Everything is read from environment variables (see .env.example).
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # --- LLM provider ---
    # "gemini" (free tier, recommended) or "groq" (also free, very fast)
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini")

    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    # --- Crawler limits (keeps free-tier token usage sane) ---
    MAX_FILES: int = int(os.getenv("MAX_FILES", "120"))
    MAX_FILE_CHARS: int = int(os.getenv("MAX_FILE_CHARS", "6000"))
    MAX_TOTAL_CHARS: int = int(os.getenv("MAX_TOTAL_CHARS", "300000"))

    # File types the crawler will actually read.
    ALLOWED_EXTENSIONS = {
        ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rb",
        ".rs", ".c", ".cpp", ".h", ".hpp", ".cs", ".php", ".swift",
        ".kt", ".md", ".json", ".yaml", ".yml", ".toml", ".sql",
        ".ipynb"
    }

    # Directories the crawler will never walk into.
    IGNORED_DIRS = {
        ".git", "node_modules", "venv", ".venv", "__pycache__",
        "dist", "build", ".next", ".idea", ".vscode", "coverage",
        "vendor", "target", ".pytest_cache",
    }

    # Where repos get cloned to temporarily.
    CLONE_DIR: str = os.getenv("CLONE_DIR", "/tmp/repo_explainer_clones")

    # CORS: which frontend origins may call this API.
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")


settings = Settings()
