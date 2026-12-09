"""Prepara e, com --apply, atualiza o rascunho BACEN pela CLI Lakeview."""

import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess


PROFILE = os.environ.get("BACEN_DATABRICKS_PROFILE")
DASHBOARD_ID = os.environ.get("BACEN_DASHBOARD_ID")
NAME = "Inteligência Financeira de Consórcios - Monitor BACEN 2025"
PINK, PALE_PINK, DEEP_PINK = "#EC4899", "#F9A8D4", "#BE185D"
GRAPHITE, WHITE, GRAY = "#1C1C1C", "#FFFFFF", "#A1A1AA"
ARTIFACTS = Path(__file__).resolve().parents[1] / ".local"


def lakeview(command, *arguments):
    result = subprocess.run(
        ["databricks", "lakeview", command, DASHBOARD_ID, *arguments,
         "--profile", PROFILE, "--output", "json"],
        check=True, stdout=subprocess.PIPE, encoding="utf-8",
    )
    return result.stdout


def both_modes(color):
    return {"light": color, "dark": color}


def definition(resource):
    if resource["display_name"] != NAME or (DASHBOARD_ID and resource["dashboard_id"] != DASHBOARD_ID):
        raise ValueError("A definição não pertence ao dashboard BACEN esperado.")
    return json.loads(resource["serialized_dashboard"])


def customize(original):
    dashboard = deepcopy(original)
    theme = dashboard["uiSettings"]["theme"]
    theme.update(
        canvasBackgroundColor=both_modes("#0D0D0D"),
        widgetBackgroundColor=both_modes(GRAPHITE),
        widgetBorderColor=both_modes(PINK),
        selectionColor=both_modes(PALE_PINK),
        fontColor=both_modes(WHITE),
        gridLineColor=both_modes("#3F3F46"),
        axisLineColor=both_modes(GRAY),
        visualizationColors=[PINK, PALE_PINK, DEEP_PINK],
        widgetCornerRadius=12,
        widgetPadding=16,
        widgetMargin=12,
    )
    fonts = theme.setdefault("fontSettings", {})
    for category, color in (
        ("base", WHITE), ("widgetTitle", WHITE),
        ("widgetDescription", GRAY), ("fieldTitle", WHITE), ("fieldValue", WHITE),
    ):
        fonts.setdefault(category, {})["fontColor"] = both_modes(color)

    for page in dashboard["pages"]:
        for item in page["layout"]:
            widget = item["widget"]
            extensions = widget.get("specExtensions", {})
            for key in ("widgetBackgroundColor", "widgetBorderColor"):
                if key in extensions:
                    extensions[key] = deepcopy(theme[key])
            name = widget["name"]
            if name in ("card_selic_acumulada", "card_dias_uteis", "card_taxa_media"):
                widget["spec"]["encodings"]["value"]["style"]["foreground"] = PINK
            if name == "linha_selic_mensal":
                widget["spec"]["mark"]["colors"] = [{"hex": PINK}]
            if name == "coluna_rendimentos":
                widget["spec"]["mark"]["colors"] = [{"hex": PALE_PINK}]
    return dashboard


def without_style(dashboard):
    result = deepcopy(dashboard)
    result["uiSettings"].pop("theme")
    for page in result["pages"]:
        for item in page["layout"]:
            widget = item["widget"]
            extensions = widget.get("specExtensions", {})
            for key in ("widgetBackgroundColor", "widgetBorderColor"):
                extensions.pop(key, None)
            spec = widget.get("spec", {})
            if spec.get("widgetType") == "counter":
                spec["encodings"]["value"].get("style", {}).pop("foreground", None)
            if spec.get("widgetType") in ("line", "bar"):
                spec.get("mark", {}).pop("colors", None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Backup Lakeview para validar offline.")
    parser.add_argument("--apply", action="store_true", help="Atualiza somente o rascunho.")
    args = parser.parse_args()
    if args.snapshot and args.apply:
        parser.error("--apply requer uma leitura atual da API.")

    if not args.snapshot and not (PROFILE and DASHBOARD_ID):
        parser.error("Defina BACEN_DATABRICKS_PROFILE e BACEN_DASHBOARD_ID para acessar o dashboard.")

    raw = args.snapshot.read_text(encoding="utf-8-sig") if args.snapshot else lakeview("get")
    resource = json.loads(raw)
    original = definition(resource)
    ARTIFACTS.mkdir(exist_ok=True)
    backup = ARTIFACTS / f"bacen-{resource['etag']}.json"
    if not backup.exists():
        with backup.open("x", encoding="utf-8") as file:
            file.write(raw)

    candidate = customize(original)
    serialized = json.dumps(candidate, ensure_ascii=False, allow_nan=False)
    if without_style(json.loads(serialized)) != without_style(original):
        raise ValueError("Foram detectadas alterações fora da aparência.")
    print(f"Backup: {backup}")
    if not args.apply or candidate == original:
        print("JSON validado. Nenhuma atualização necessária nesta execução.")
        return

    request = ARTIFACTS / f"bacen-update-{resource['etag']}.json"
    request.write_text(
        json.dumps({"etag": resource["etag"], "serialized_dashboard": serialized}),
        encoding="utf-8",
    )
    lakeview("update", "--json", f"@{request}")
    saved = json.loads(lakeview("get"))
    if definition(saved) != candidate or saved["warehouse_id"] != resource["warehouse_id"]:
        raise ValueError("O rascunho retornado pela API diverge da alteração validada.")
    print(f"Rascunho atualizado e conferido (ETag {saved['etag']}).")


if __name__ == "__main__":
    main()
