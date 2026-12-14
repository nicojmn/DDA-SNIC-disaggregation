import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # NVMe-oF plots
    """)


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import plotly.graph_objects as go
    import plotly.express as px

    return mo, pd, px


@app.cell
def _(pd):
    def Bps_to_GBps(col):
        return round(col / pow(1000, 3), 2)

    def prune_columns(df):
        return df[["TIME", "y_BW_TS", "y_IO_BYTES_TS", "TRANSPORT"]]


    operations = ("read", "write", "randread", "randwrite")

    read_k, write_k, randread_k, randwrite_k = (prune_columns(pd.read_csv(f"./kernel-csv/{op}-TIME.csv")) for op in operations)
    read_s, write_s, randread_s, randwrite_s = (prune_columns(pd.read_csv(f"./spdk-csv/{op}-TIME.csv")) for op in operations)

    read_k, write_k, randread_k, randwrite_k = (df.assign(y_BW_TS=Bps_to_GBps(df["y_BW_TS"]), y_IO_BYTES_TS=Bps_to_GBps(df["y_IO_BYTES_TS"])) for df in (read_k, write_k, randread_k, randwrite_k))
    read_s, write_s, randread_s, randwrite_s = (df.assign(y_BW_TS=Bps_to_GBps(df["y_BW_TS"]), y_IO_BYTES_TS=Bps_to_GBps(df["y_IO_BYTES_TS"])) for df in (read_s, write_s, randread_s, randwrite_s))

    read_s
    return (
        Bps_to_GBps,
        randread_k,
        randread_s,
        randwrite_k,
        randwrite_s,
        read_k,
        read_s,
        write_k,
        write_s,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Read
    """)


@app.cell
def _(px):
    def plot_bandwidth(df, title):
        plot_df = df[["TIME", "y_BW_TS", "TRANSPORT"]].sort_values(
            ["TRANSPORT", "TIME"]
        )

        fig = px.line(
            plot_df,
            x="TIME",
            y="y_BW_TS",
            color="TRANSPORT",
            title=title,
            labels={
                "TIME": "Time (s)",
                "y_BW_TS": "Bandwidth (GB/s)",
                "TRANSPORT": "Transport",
            },
            color_discrete_map={"TCP": "#1f77b4", "RDMA": "#d62728"},
            category_orders={"TRANSPORT": ["TCP", "RDMA"]},
        )

        fig.update_traces(
            line={"width": 2},
            hovertemplate=(
                "Time: %{x}<br>"
                "Bandwidth: %{y:.2f} GB/s"
                "<extra></extra>"
            ),
        )

        fig.update_layout(
            template="plotly_white",
            hovermode="x unified",
            xaxis={
                "range": [0, 600],
                "tickmode": "linear",
                "tick0": 0,
                "dtick": 50,
            },
            yaxis={"rangemode": "tozero"},
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "right",
                "x": 1,
            },
        )

        return fig

    return


@app.cell
def _(pd, px):
    def plot_bandwidth_comparison(
        kernel_df,
        spdk_df,
        title,
        use_io_bytes=False,
    ):
        metric = "y_IO_BYTES_TS" if use_io_bytes else "y_BW_TS"

        kernel_plot = (
            kernel_df[["TIME", metric, "TRANSPORT"]]
            .rename(columns={metric: "BANDWIDTH_GBPS"})
            .assign(IMPLEMENTATION="Kernel")
        )

        spdk_plot = (
            spdk_df[["TIME", metric, "TRANSPORT"]]
            .rename(columns={metric: "BANDWIDTH_GBPS"})
            .assign(IMPLEMENTATION="SPDK")
        )

        combined = pd.concat(
            [kernel_plot, spdk_plot],
            ignore_index=True,
        ).sort_values(["IMPLEMENTATION", "TRANSPORT", "TIME"])

        fig = px.line(
            combined,
            x="TIME",
            y="BANDWIDTH_GBPS",
            color="IMPLEMENTATION",
            line_dash="TRANSPORT",
            title=title,
            labels={
                "TIME": "Time",
                "BANDWIDTH_GBPS": "Bandwidth (GB/s)",
                "IMPLEMENTATION": "Implementation",
                "TRANSPORT": "Transport",
            },
            color_discrete_map={
                "Kernel": "#1f77b4",
                "SPDK": "#d62728",
            },
            category_orders={
                "IMPLEMENTATION": ["Kernel", "SPDK"],
                "TRANSPORT": ["TCP", "RDMA"],
            },
            custom_data=["IMPLEMENTATION", "TRANSPORT"],
        )

        fig.update_traces(
            line={"width": 2},
            hovertemplate=(
                "Implementation: %{customdata[0]}<br>"
                "Transport: %{customdata[1]}<br>"
                "Time: %{x}<br>"
                "Bandwidth: %{y:.2f} GB/s"
                "<extra></extra>"
            ),
        )

        fig.update_layout(
            template="plotly_white",
            hovermode="x unified",
            xaxis={
                "tickmode": "auto",
                "nticks": 13,
                "rangemode": "tozero",
            },
            yaxis={
                "tickmode": "auto",
                "nticks": 8,
                "rangemode": "tozero",
            },
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "right",
                "x": 1,
            },
        )

        fig.write_image(
        f"{title.replace(' ', '_').lower()}.pdf",
        width=1000,
        height=500,
        scale=2,
        )

        return fig

    return (plot_bandwidth_comparison,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Bandwidth over time
    """)


@app.cell
def _(plot_bandwidth_comparison, read_k, read_s):
    plot_bandwidth_comparison(read_k, read_s, "Read Bandwidth Comparison").show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Total throughput
    """)


@app.cell
def _(plot_bandwidth_comparison, read_k, read_s):
    plot_bandwidth_comparison(read_k, read_s, "Read total throughput", use_io_bytes=True).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Write
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Bandwidth over time
    """)


@app.cell
def _(plot_bandwidth_comparison, write_k, write_s):
    plot_bandwidth_comparison(write_k, write_s, "Write Bandwidth Comparison", use_io_bytes=False).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Total throughput
    """)


@app.cell
def _(plot_bandwidth_comparison, write_k, write_s):
    plot_bandwidth_comparison(write_k, write_s, "Write total throughput", use_io_bytes=True).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Randread
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Bandwidth over time
    """)


@app.cell
def _(plot_bandwidth_comparison, randread_k, randread_s):
    plot_bandwidth_comparison(randread_k, randread_s, "Randread Bandwidth Comparison", use_io_bytes=False).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Total throughput
    """)


@app.cell
def _(plot_bandwidth_comparison, randread_k, randread_s):
    plot_bandwidth_comparison(randread_k, randread_s, "Randread total throughput", use_io_bytes=True).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Randwrite
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Bandwidth over time
    """)


@app.cell
def _(plot_bandwidth_comparison, randwrite_k, randwrite_s):
    plot_bandwidth_comparison(randwrite_k, randwrite_s, "Randwrite Bandwidth Comparison", use_io_bytes=False).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Total throughput
    """)


@app.cell
def _(plot_bandwidth_comparison, randwrite_k, randwrite_s):
    plot_bandwidth_comparison(randwrite_k, randwrite_s, "Randwrite total throughput", use_io_bytes=True).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # TCP block size
    """)


@app.cell
def _(Bps_to_GBps, pd):
    def Bps_to_MBps(col):
        return round(col / pow(1000, 2), 2)

    spdk_bs = pd.read_csv("./spdk-csv/bs.csv")
    spdk_bs = spdk_bs.assign(y_BW_TS=Bps_to_MBps(spdk_bs["y_BW_TS"]), y_IO_BYTES_TS=Bps_to_GBps(spdk_bs["y_IO_BYTES_TS"]))
    spdk_bs = spdk_bs[["TIME", "y_BW_TS", "y_IO_BYTES_TS", "BS_SIZE"]]

    spdk_bs
    return Bps_to_MBps, spdk_bs


@app.cell
def _(pd, px):
    import re
    def plot_bw_bs_overtime(
        df,
        title="Bandwidth per block size over time",
    ):
        data = df[["TIME", "y_BW_TS", "BS_SIZE"]].copy()

        data["TIME"] = pd.to_numeric(data["TIME"], errors="coerce")
        data["y_BW_TS"] = pd.to_numeric(data["y_BW_TS"], errors="coerce")
        data["BS_SIZE"] = data["BS_SIZE"].astype(str).str.strip().str.upper()
        data = data.dropna(subset=["TIME", "y_BW_TS", "BS_SIZE"])

        # Sort sizes numerically: 4K, 8K, 16K, ..., 1M, 4M, ...
        def block_size_in_bytes(value):
            match = re.fullmatch(
                r"(\d+(?:\.\d+)?)\s*([KMGT]?)(?:I?B)?",
                value,
            )
            if match is None:
                return float("inf")

            number = float(match.group(1))
            unit = match.group(2)
            multiplier = {
                "": 1,
                "K": 1024,
                "M": 1024**2,
                "G": 1024**3,
                "T": 1024**4,
            }[unit]
            return number * multiplier

        data["_BS_BYTES"] = data["BS_SIZE"].map(block_size_in_bytes)
        data = data.sort_values(["_BS_BYTES", "TIME"])

        block_size_order = (
            data[["BS_SIZE", "_BS_BYTES"]]
            .drop_duplicates()
            .sort_values("_BS_BYTES")["BS_SIZE"]
            .tolist()
        )

        figure = px.line(
            data,
            x="TIME",
            y="y_BW_TS",
            color="BS_SIZE",
            title=title,
            labels={
                "TIME": "Time (s)",
                "y_BW_TS": "Bandwidth (MB/s)",
                "BS_SIZE": "Block size",
            },
            category_orders={"BS_SIZE": block_size_order},
        )

        figure.update_traces(
            mode="lines",
            line={"width": 2},
            hovertemplate=(
                "Block size: %{fullData.name}<br>"
                "Time: %{x:.0f} s<br>"
                "Bandwidth: %{y:.2f} MB/s"
                "<extra></extra>"
            ),
        )

        # Ticks adapt to the time and bandwidth ranges of each DataFrame.
        figure.update_xaxes(
            tickmode="auto",
            nticks=15,
            rangemode="tozero",
            showgrid=True,
        )
        figure.update_yaxes(
            tickmode="auto",
            nticks=10,
            rangemode="tozero",
            showgrid=True,
        )

        figure.update_layout(
            hovermode="x unified",
            legend_title_text="Block size",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
            ),
            template="plotly_white",
        )

        return figure



    return (plot_bw_bs_overtime,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Write
    """)


@app.cell
def _(plot_bw_bs_overtime, spdk_bs):
    plot_bw_bs_overtime(spdk_bs).show()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # I/O Depth
    """)


@app.cell
def _(Bps_to_GBps, Bps_to_MBps, pd):
    spdk_iodepth = pd.read_csv("./spdk-csv/iodepth.csv")
    spdk_iodepth = spdk_iodepth.assign(y_BW_TS=Bps_to_MBps(spdk_iodepth["y_BW_TS"]), y_IO_BYTES_TS=Bps_to_GBps(spdk_iodepth["y_IO_BYTES_TS"]))
    spdk_iodepth = spdk_iodepth[["TIME", "y_BW_TS", "y_IO_BYTES_TS", "DEPTH"]]

    spdk_iodepth
    return (spdk_iodepth,)


@app.cell
def _(pd, px):
    def plot_bw_iodepth_overtime(
        df,
        title="Bandwidth per I/O depth over time",
    ):
        data = df[["TIME", "y_BW_TS", "DEPTH"]].copy()

        data["TIME"] = pd.to_numeric(data["TIME"], errors="coerce")
        data["y_BW_TS"] = pd.to_numeric(data["y_BW_TS"], errors="coerce")
        data["DEPTH"] = data["DEPTH"].astype(str).str.strip().str.upper()
        data = data.dropna(subset=["TIME", "y_BW_TS", "DEPTH"])

        # Sort depths numerically
        data["_DEPTH_NUM"] = pd.to_numeric(data["DEPTH"], errors="coerce")
        data = data.sort_values(["_DEPTH_NUM", "TIME"])

        depth_order = (
            data[["DEPTH", "_DEPTH_NUM"]]
            .drop_duplicates()
            .sort_values("_DEPTH_NUM")["DEPTH"]
            .tolist()
        )

        figure = px.line(
            data,
            x="TIME",
            y="y_BW_TS",
            color="DEPTH",
            title=title,
            labels={
                "TIME": "Time (s)",
                "y_BW_TS": "Bandwidth (MB/s)",
                "DEPTH": "I/O Depth",
            },
            category_orders={"DEPTH": depth_order},
        )

        figure.update_traces(
            mode="lines",
            line={"width": 2},
            hovertemplate=(
                "I/O Depth: %{fullData.name}<br>"
                "Time: %{x:.0f} s<br>"
                "Bandwidth: %{y:.2f} MB/s"
                "<extra></extra>"
            ),
        )

        # Ticks adapt to the time and bandwidth ranges of each DataFrame.
        figure.update_xaxes(
            tickmode="auto",
            nticks=15,
            rangemode="tozero",
            showgrid=True,
        )
        figure.update_yaxes(
            tickmode="auto",
            nticks=10,
            rangemode="tozero",
            showgrid=True,
        )

        figure.update_layout(
            hovermode="x unified",
            legend_title_text="I/O Depth",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
            ),
            template="plotly_white",
        )

        return figure


    return (plot_bw_iodepth_overtime,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Write
    """)


@app.cell
def _(plot_bw_iodepth_overtime, spdk_iodepth):
    plot_bw_iodepth_overtime(spdk_iodepth).show()


if __name__ == "__main__":
    app.run()
