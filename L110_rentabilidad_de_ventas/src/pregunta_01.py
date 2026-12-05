from pathlib import Path
import numpy as np

import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    activity = Path(__file__).resolve().parents[1]
    data = pd.read_csv(
        activity / "data/superstore_orders.csv.gz",
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
    )
    data["loss_line"] = data["Profit"].lt(0)
    # Solo las líneas negativas aportan a la pérdida, expresada como un valor positivo.
    data["lost_profit"] = -data["Profit"].clip(upper=0)
    bands = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    data["discount_band"] = np.select(
        [data["Discount"].eq(0), data["Discount"].le(0.05), data["Discount"].le(0.10)],
        bands[:3],
        default=bands[3],
    )
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    summary = pd.DataFrame(
        [
            {
                "lines": len(data),
                "orders": data["Order ID"].nunique(),
                "sales": sales,
                "profit": profit,
                "profit_margin": profit / sales,
                "loss_lines": int(data["loss_line"].sum()),
                "loss_line_rate": data["loss_line"].mean(),
                "lost_profit": data["lost_profit"].sum(),
            }
        ]
    )
    discounts = (
        data.groupby("discount_band")
        .agg(
            lines=("Sales", "size"),
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            loss_line_rate=("loss_line", "mean"),
            lost_profit=("lost_profit", "sum"),
        )
        .reindex(bands)
        .reset_index()
    )
    discounts["profit_margin"] = discounts["profit"] / discounts["sales"]
    discounts = discounts[
        [
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ]
    ]
    segments = (
        data.groupby(["Customer Segment", "Product Category"])
        .agg(
            lines=("Sales", "size"),
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            lost_profit=("lost_profit", "sum"),
        )
        .reset_index()
    )
    segments["profit_margin"] = segments["profit"] / segments["sales"]
    priority = (
        segments.loc[segments["lines"].ge(100)]
        .sort_values("lost_profit", ascending=False)
        .head(5)
    )
    priority = priority[
        [
            "Customer Segment",
            "Product Category",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "lost_profit",
        ]
    ].reset_index(drop=True)
    submission = activity / "submission"
    submission.mkdir(exist_ok=True)
    for table, filename in [
        (summary, "profitability_summary.csv"),
        (discounts, "discount_summary.csv"),
        (priority, "priority_segments.csv"),
    ]:
        table.to_csv(submission / filename, index=False)
    return summary, discounts, priority
