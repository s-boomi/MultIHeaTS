from pathlib import Path
from typing import Any

import numpy as np
import pyarrow as pa


class TempProfileExporter:
    def __init__(self, fmt: str, result_name: str, output_folder: Path | None):
        self._fmt = fmt
        self._result_name = result_name
        self._output_folder = output_folder

    def export(
        self,
        temps: np.ndarray[tuple[int, int], np.dtype[np.float64]],
        depth_labels: np.ndarray[tuple[int], np.dtype[np.float64]],
    ) -> Any:
        if self._fmt == "arrow":
            table = pa.Table.from_arrays(temps.T, names=depth_labels.astype("str"))
            if self._output_folder is not None:
                with (
                    pa.OSFile(
                        self._output_folder / (self._result_name + ".arrow"), "wb"
                    ) as sink,
                    pa.ipc.new_file(sink, schema=table.schema) as writer,
                ):
                    writer.write_table(table)
            return table

        if self._fmt == "h5":
            return
