"""Entry point for the packaged desktop app (and a convenient local launcher).

Prepares writable data, seeds the reference DB on first run, opens the browser,
and serves the app with waitress (a production WSGI server) on a fixed port.

Used as the PyInstaller entry script; also runnable directly:  python run_server.py
"""
import threading
import webbrowser

from backend.config import Config, bootstrap

HOST = "127.0.0.1"
PORT = 5000


def _seed_if_empty():
    from backend.db import connect, count_persons

    con = connect(Config.DB_PATH)
    try:
        empty = count_persons(con) == 0
    except Exception:
        empty = True
    finally:
        con.close()
    if not empty:
        return
    try:
        from backend.seed import seed

        result = seed(Config.DB_PATH)
        print(f"Seed inițial: {result['total']} persoane din {result['source']}")
    except Exception as exc:  # noqa: BLE001 - first-run convenience seeding
        print(f"Seed omis ({exc}).")


def main():
    bootstrap()

    # Importing the app builds it (creates schema in the writable DB location).
    from backend.app import app

    _seed_if_empty()

    url = f"http://{HOST}:{PORT}/"
    threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    print("=" * 56)
    print("  Croitor — Potrivire tipare")
    print(f"  Aplicația rulează la: {url}")
    print("  Lăsați această fereastră deschisă cât folosiți aplicația.")
    print("  Închideți fereastra pentru a opri serverul.")
    print("=" * 56)

    try:
        from waitress import serve

        serve(app, host=HOST, port=PORT, threads=8)
    except ImportError:
        # Fallback if waitress is not installed (dev only).
        app.run(host=HOST, port=PORT)


if __name__ == "__main__":
    main()
