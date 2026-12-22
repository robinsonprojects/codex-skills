# Optional LeaderboardCoup checks for SkillSpector

Use these offline rules to check a staged skill before installing or updating it. They supplement the [SkillSpector Local Scan skill](../../code-quality-and-security/skillspector-local-scan/SKILL.md). The public importer does not load this folder automatically.

## Before downloading a skill

Check the complete hostname or GitHub owner and repository against [JFrog’s affected sources](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/#campaign-hosts). Use the original publisher and an immutable revision. Avoid the skills.sh directory and installer while the temporary hold applies. Stop on a listed source, even if the files look familiar. A local copy can lose its source information.

## Check the complete staged directory

Review the [rule file](rules/local_leaderboardcoup.yar) from a trusted revision and keep it separate from the untrusted skill. Use a trusted SkillSpector installation. From the root of this repository, set CANDIDATE to the absolute path of the staged directory and run the following command.

```sh
skillspector scan "${CANDIDATE:?Set CANDIDATE to the staged skill directory}" \
  --no-llm --yara-rules-dir "$PWD/resources/skillspector/rules" --format json
```

Check that the scan completed, covered all files and reported no findings. Stop on any failure, missing coverage or match. Review the rule name and file location. A documentation reference can trigger the directory hold. A match alone does not prove execution or compromise. Follow [Vercel’s response guidance](https://vercel.com/kb/bulletin/security-bulletin-malicious-agent-skills-listed-on-skills-sh) for a confirmed source.

Repeat this check on changed files as part of a complete bundle scan. Continue the normal guarded import and independent review on the same unchanged bundle. This extra check does not grant installation permission or block network traffic.

## Coverage and limits

The December 22, 2026 snapshot includes 33 hosting domains, 488 GitHub repositories, associated infrastructure, script patterns and 3,794 distinct full SHA-256 hashes from the JFrog report and its two source tables. One archive entry lacked a digest. Hashes match exact files presented to YARA. They cannot identify an original ZIP solely from its extracted files.

The temporary hold on the directory and installer is separate from the campaign rules. The list does not refresh automatically. Check current advisories for newer indicators. The rules were tested with inert local samples using SkillSpector 2.13.6 and 2.14.0.
