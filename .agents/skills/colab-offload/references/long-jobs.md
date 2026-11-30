# Long jobs and build measurements

## Run and recover

- Check `colab run --help` or `colab exec --help` for timeout behaviour. Recent upstream versions use an output-idle timeout. Set a separate wall-clock deadline, including for cleanup. See the [official runner notes](https://github.com/googlecolab/google-colab-cli/blob/main/docs/05_run_command.md).
- If the job needs to survive a dropped client connection, launch a detached process in a job-specific remote directory. Use a unique job ID and a launch guard so a lost reply cannot start a second copy. Check that the process started from a separate call. Write a final record with the job ID and exit code after all output has been flushed.
- Poll within the deadline. Distinguish a disconnected client, a vanished VM, a process that died without a final record, and a finished job. Use a structured status file or match the exact status line. Some CLI versions echo cell source and a loose search for a success marker can match that echo.
- For builds, require the expected number of test shards or checks and validate their exit codes. Install and run the relevant toolchain explicitly. In Python wrappers, use `subprocess.run(..., check=True)` or propagate the subprocess return code. An IPython `!command` alone might leave the cell successful after the command fails. Save partial logs on failures when the VM is still reachable.
- Download and verify outputs, then stop the job's runtime. If the session disappears before results come back, treat the job as incomplete. Only retry if the job is idempotent or can resume from a checkpoint, and time and units still allow it. Use real checkpoints for work that exceeds a single runtime's likely lifetime.

## Package and build

- For a committed snapshot, an archive of a reviewed revision avoids picking up dirty files and untracked scratch files. Inspect the archive's manifest and content. Committed files can still contain secrets, and a Git archive omits history and submodule contents. Supply any required inputs or history through an approved source. Check that tasks depending on Git history actually ran.
- Default to a fresh runtime and build directory. If reusing an authorised cache, key it by the inputs that affect it, including repository, toolchain, target, profile and feature set. When syncing into a fixed source directory, update the mtimes of changed files and preserve those of unchanged files. Extracting archives with old mtimes into a reused build tree can give Cargo or Make a false cache hit.
- Keep session metadata and raw CLI diagnostics private. Failed transfer logs can include runtime URLs with credentials. Check logs and archive contents before sharing.

## Historical evidence from the supplied guide

These are measurements from one Rust workspace and one Google AI Ultra account on 25–26 November 2026. They are useful for picking a first CPU shape to measure.

| CPU runtime | Reported cores and RAM | Cold `cargo test --workspace --no-run` | Estimated compute units for the build |
|---|---|---|---|
| High memory | 8 cores, 50 GB | 14 min 12 s, 133 crates | 0.062 |
| Standard | 2 cores, 12 GB | 61 min 43 s to 65 min 48 s, 115 and 134 crates | 0.082–0.088 |

The guide estimated units by multiplying observed rates (0.26 and 0.08 units/hr respectively) by build time. It excluded other session overhead. The high-memory run also used a different Rust compiler frontend setting. The comparison suggests trying high-memory CPU first for a substantial cold build. Benchmark the actual workload end to end and report cold and warm runs separately. Confirm current capacity and terms before relying on the measured rates. Allocation failures in the guide occurred below its earlier observed limits.
