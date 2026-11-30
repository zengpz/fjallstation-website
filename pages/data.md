# The data folder

All data is in one folder, the Färdkost folder. Each of the three calls reads one part of it. The default folder is `./fardkost`.

```
fardkost/
  corpus/<set>/part-*.parquet       text
  instruct/<set>/part-*.parquet     chats
  env/tasks-<name>/part-*.parquet   tasks of Env
```

A set is a folder with one or more Parquet part files. You can have many sets and any of the three parts.

| Part | A row holds |
|---|---|
| `corpus` | `id`, `text`, `source` |
| `instruct` | `id`, `messages` |
| `env` | `id`, `prompt`, `model_name`, `spec` (the settings of the task), `reference_outputs` (the reference values) and, for some tasks, data files |

## The example

`fjallstation example ./fardkost` copies a small example of this form into the folder: five texts, five chats and five tasks.

| Task id | What the agent builds | Kind |
|---|---|---|
| `example-heated-room` | a room as one heat capacity with a heater | a small task with every number in the text |
| `example-heating-curve` | supply and return temperature setpoints with blocks of the Buildings library | a task from a library model |
| `example-pid-controller` | a comparison of PID controllers of two libraries | a task from a library model |
| `example-return-pipe` | the outlet temperature of a district-heating pipe | a task from measured data |
| `example-heat-pump` | the electric energy of an air-to-water heat pump | a task from measured data |

The two tasks from measured data use open datasets under CC BY 4.0. The task text ends with the credit and says what was changed.

- `example-return-pipe`: IMOS-SWIL District Heating Dataset, version 1.0.0, by K. Faghih Niresi, C. Møller Jensen, C. S. Kallesøe, R. Wisniewski and O. Fink (2026), https://doi.org/10.5281/zenodo.23127439.
- `example-heat-pump`: High-Resolution Datasets of Thermal Dynamics, Heat Pump Operation, and Grid Interaction in Three Experimental Buildings, by J. Wachter and others, Karlsruhe Institute of Technology (2026), https://doi.org/10.5281/zenodo.21157950.

## Tasks of your own

A task needs reference values. Take them from a reference model that you simulate in the task image, or from measured data. Then write the rows as a Parquet file into a folder `env/tasks-<name>`.

The [full document](https://github.com/zengpz/fjallstation/blob/main/docs/data.md) on GitHub has every column, the settings of a task, and the rules that the server checks.
