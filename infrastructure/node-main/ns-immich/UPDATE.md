# Immich updates

Follow [repository policy](../../../AGENTS.md) for all four images.
If an automatic mobile update breaks compatibility, retain local copies,
pause affected uploads and request a reviewed server update. Verify catch-up
on each affected phone after compatibility is restored.

## Scope and prerequisites

- Read [owner decisions](system.md), [node facts](../system.md) and [Immich operations](README.md).
- Read [Argo operations](../ns-argo/SETUP.md) and
  [monitoring operations](../ns-monitoring/README.md).
- Use local kubectl with its configured context, starting with
  `kubectl get nodes -o wide`. Inspect Git status, Argo state, deployed image
  digests, workload health and current database backup status. Preserve unrelated
  changes. Do not print credentials, tokens or personal photo metadata.
- Keep all temporary files and downloaded references in repository-root tmp/;
  set TMPDIR to that absolute path. Never commit them.
- If the owner names a release, assess that release. Otherwise select the
  current stable release after reviewing supported upgrade paths and mobile
  compatibility. No prerelease or mutable latest/release tags.

## Review the complete release change

1. Identify the deployed server/ML release and exact database/extension and
   Valkey versions. Compare live state with Git; resolve unexplained drift first.
2. Review upstream release notes for every intervening version, upgrade guidance
   and breaking changes. iPhone apps update automatically; check their versions
   with the owner if not otherwise observable, including the wife's after she
   is onboarded. Use the selected release's compatibility policy, not an assumed
   universal exact-minor-version rule. Explain any client action needed.
3. Obtain the target release's Compose file and compare with the previous
   recorded reference. Compare a fixed official Helm chart revision against
   the recorded chart reference as well. Charts and application releases may
   advance independently. Never assume mutable main matches a release.
4. Check images, environment variables, configuration schema/defaults, paths,
   permissions, probes, ports, resources, database extensions, migrations,
   backup/restore procedures and metrics. Review applicable library-chart
   behavior if a chart change affects generated workloads. Do not install Helm.
5. Record the reviewed release/chart references and relevant differences in the
   update description. A Renovate image-only PR is not proof this review ran.

## Prepare the change and recovery point

- Update immich-server and immich-machine-learning as one reviewed release
  change, with matching release versions and exact pinned digests. Keep
  automerge off. Check the [Renovate rules](../../../renovate.json) and
  [Dependency Dashboard](https://github.com/jberndsen/homelab/issues/2)
  for all four images. Only the server and ML share a release group.
- Keep PostgreSQL and Valkey updates separate. If a target release requires a
  prerequisite database/extension migration, document and execute the supported
  sequence separately before the application update. Never substitute a new
  PostgreSQL major-version tag for a migration procedure.
- Translate upstream configuration changes into the existing Kustomize
  manifests. Preserve media-playback priority, NAS paths, user storage layout,
  private HTTP access, code-managed settings and agreed backup retention.
- Render affected overlays, validate application/Prometheus configuration as
  appropriate, and review server dry-run/diff. Check scope and secret hygiene.
  Review any Argo prune/delete action explicitly; do not delete PVCs or use
  force/replace as an update shortcut.
- Before pushing or merging a deploying change, take a fresh application-native
  [database backup](README.md#native-backup-and-preservation). Verify
  successful completion and the nonempty NAS file; record its identity privately
  and protect the pre-update recovery point from routine retention until the
  update is accepted. Confirm required asset-file availability and describe the
  limits of recovery protection. A VM backup does not replace this step.
- For changes that require a coordinated asset/database recovery point, follow
  upstream guidance and the application's documented procedure. Do not claim
  current NAS files plus a dump are an independent historical asset backup.
  If the upgrade needs additional protection, agree on a recovery point
  with the owner before deployment.

## Deploy and verify

1. Follow the repository's current branch/PR workflow. Review the concrete diff
   and complete release/backup checks before pushing or merging to a branch
   Argo deploys. Do not manually apply Argo-owned workload changes.
2. Wait for Argo sync and each affected rollout. Inspect readiness, startup and
   migration errors, events and restart/OOM evidence. Verify actual running
   digests. Bound waits and investigate failures instead of retrying blindly.
3. Run the [smoke checks](README.md#update-smoke-checks). Use disposable assets for deletion checks and never alter
   the owner's real library to test an update. Verify existing media playback
   and relevant Grafana views/scrape targets; inspect resource contention.
4. Distinguish completed checks from owner-dependent iPhone checks still pending.
   Pod readiness alone is not a successful application update. Stop further
   rollout changes if material checks fail and investigate.

## Failure handling and documentation

Do not blindly roll back images: Immich does not support downgrades, and a
migrated database may not work with the previous release. Preserve evidence
and the pre-update recovery point. Use the release-compatible documented
recovery procedure, coordinating Argo automation before restoring. Destructive
restoration of production data requires a concrete owner-approved recovery
action; an update request does not authorize discarding library changes.

Update application setup/update/recovery documentation, upstream reference
versions and affected monitoring instructions. Update system records only for
durable changed facts, not discoverable image versions or usage snapshots.
Check links and commands. Report old/new versions, relevant upstream changes,
backup verification, rollout/smoke evidence and remaining limitations. Do not
claim recovery was tested unless it actually was; an isolated restore exercise
is not part of routine updates by default.

## Release references

Check the [production overlay](overlays/prod/kustomization.yaml),
[deployed image pins](base) and [managed settings](base/immich.json).
Use the last reviewed [v4.0.1 release](https://github.com/immich-app/immich/releases/tag/v4.0.1),
[Compose file](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/docker/docker-compose.yml)
and [chart 0.14.0](https://github.com/immich-app/immich-charts/tree/65198d337f8d3dd295b2b9adda79751a533789ee/charts/immich)
(app v4.0.0, common 5.4.0) for comparison. Compose uses PostgreSQL 19.
The local installation retains PostgreSQL 17 with VectorChord and pgvector.
Keep the TCP readiness check during socket-only database initialization.
Refresh these references after each accepted release.

Upstream references: [upgrading](https://docs.immich.app/install/upgrading/),
[backup and restore](https://docs.immich.app/administration/backup-and-restore/),
[Compose installation](https://docs.immich.app/install/docker-compose/),
[official chart](https://github.com/immich-app/immich-charts).
