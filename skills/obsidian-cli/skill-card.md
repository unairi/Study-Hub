## Description:

Guides agents in using Obsidian's CLI to manage notes, tasks, search, properties, links, and vault settings.

This skill is ready for commercial/non-commercial use.

## Publisher:

[mebusw](https://clawhub.ai/user/mebusw)

### License/Terms of Use:

MIT-0

## Use Case:

Agents and developers use this skill to read, write, search, and organize an Obsidian vault through the Obsidian CLI.

### Deployment Geography for Use:

Global

## Known Risks and Mitigations:

Risk: Permanent deletion or history restoration can irreversibly change vault content.

Mitigation: Review destructive commands before execution and keep backups of important vaults.

Risk: Plugin or theme installation and developer commands such as eval or CDP can change application behavior.

Mitigation: Review and authorize installation and developer commands before running them.

Risk: Broad search and read commands may expose sensitive vault content to an agent.

Mitigation: Limit vault access and review broad read or search requests.

## Reference(s):

- [Obsidian CLI documentation](https://obsidian.md/help/cli)
- [ClawHub skill release](https://clawhub.ai/mebusw/skills/obsidian-cli)
- [Server-resolved GitHub source](https://github.com/mebusw/obsidian-cli)

## Skill Output:

**Output Type(s):** [Text, Markdown, Shell commands, Guidance]

**Output Format:** [Markdown with CLI examples]

**Output Parameters:** [1D]

**Other Properties Related to Output:** [Commands require Obsidian with its CLI enabled and the app running.]

## Skill Version(s):

0.1.0 (source: ClawHub release metadata)

## Ethical Considerations:

Users should evaluate whether this skill is appropriate for their environment, review any generated or modified files before relying on them, and apply their organization's safety, security, and compliance requirements before deployment.
