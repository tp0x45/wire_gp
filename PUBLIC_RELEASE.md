# Public release preparation — RC9

This source candidate is not an instruction to make an existing private repository public. The maintainer should approve all public contents and asset rights. Source audit is heuristic and cannot inspect private Git history or remote settings.

1. Extract the FULL ZIP into a clean directory, not over RC8. Verify checksum, archive integrity, audit, local unit tests and gameplay. Keep original RC8 and all local profiles/exports separate.
2. Review the actual local repository and remote branches/tags, releases, logs and uncommitted files. Back up the existing directory and create/verify a Git bundle outside the public tree. Git bundle does not include local untracked files or hosted assets.
3. Rename the old private GitHub repository to `wire_gp_archive` only after checking name availability, privacy and backup. Point the original checkout's remote to the archive before reusing the old name. Keep the remote private and archive it read-only after verification. No deletion or force push.
4. Create a clean local `git init -b main` repository from the reviewed RC9 source. Configure GitHub noreply email. Review staged files and whitespace; commit once, tag `v2.0.0-rc9`. Do not copy `.git`, profiles, caches, virtual environments, logs or private assets.
5. Create `tp0x45/wire_gp` **private**, without pushing. Disable Actions and verify `enabled=false` before any push; never enable Actions. Push only main and the RC9 tag. Set description and topics, create draft source-only prerelease and verify its uploaded ZIP and checksum. No binary assets.
6. Review the rendered README, asset rights, licence, community files, staged source and hosted metadata. After explicit maintainer approval, change only the new repository to public. Verify a logged-out view, source download, clean clone and archive privacy. The old archive must remain private.

## Suggested GitHub metadata

Description: Retro CPU-rendered Formula-style racing simulator in Python/Pygame, born from a generative AI development experiment.

Topics: python, pygame, numpy, racing-game, 3d-game, retro-gaming, software-rendering, wireframe, simulation, motorsport, vehicle-dynamics, procedural-generation, generative-ai, ai-assisted-development, game-development.

Release title: WIRE GP v2.0.0-rc9 — First Public Release. Mark as prerelease; see RELEASE_NOTES.md. Publish source only. Check all actions settings manually; both workflow files are manual-dispatch only.
