# DEPENDENCIES.md: who owns what, who uses what

Read this before changing anything another module uses. If your change touches a row in the
"Used by" column, the modules named there must be checked, or a request sent, before you commit.

Keep it current: a commit that adds a shared thing or a new user of one updates this file.

## Modules

| Module | What it covers |
| --- | --- |
{{MODULE_ROWS}}

## Shared things

| What (table, file format, interface) | Owner | Used by (and how) |
| --- | --- | --- |
| _add each one as it is created_ | | |
