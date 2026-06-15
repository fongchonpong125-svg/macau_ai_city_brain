"""Protect Streamlit's React DOM from browser translation extensions.

Automatic page translation can replace text nodes managed by React. On the
next Streamlit rerun React may then try to remove an already-replaced node and
raise a removeChild NotFoundError.
"""
from __future__ import annotations

import streamlit.components.v1 as components


def install_browser_guard() -> None:
    """Disable automatic translation and recover once from known DOM conflict."""
    components.html(
        """
        <script>
        (() => {
          try {
            const parentWindow = window.parent;
            const doc = parentWindow.document;

            doc.documentElement.setAttribute("translate", "no");
            doc.documentElement.classList.add("notranslate");
            doc.body.setAttribute("translate", "no");
            doc.body.classList.add("notranslate");

            if (!doc.querySelector('meta[name="google"][content="notranslate"]')) {
              const meta = doc.createElement("meta");
              meta.name = "google";
              meta.content = "notranslate";
              doc.head.appendChild(meta);
            }

            if (!parentWindow.__macauCityDomGuardInstalled) {
              parentWindow.__macauCityDomGuardInstalled = true;
              parentWindow.addEventListener("error", (event) => {
                const message = String(event.message || event.error || "");
                const isKnownTranslationConflict =
                  message.includes("NotFoundError") &&
                  message.includes("removeChild");

                if (!isKnownTranslationConflict) return;

                event.preventDefault();
                event.stopImmediatePropagation();

                const recoveryKey = "macau_dom_recovered";
                if (parentWindow.sessionStorage.getItem(recoveryKey) !== "1") {
                  parentWindow.sessionStorage.setItem(recoveryKey, "1");
                  parentWindow.location.reload();
                }
              }, true);

              parentWindow.setTimeout(() => {
                parentWindow.sessionStorage.removeItem("macau_dom_recovered");
              }, 5000);
            }
          } catch (_) {
            // Keep the application usable if parent-frame access is restricted.
          }
        })();
        </script>
        """,
        height=0,
    )
