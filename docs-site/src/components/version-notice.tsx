import Link from 'next/link';
import { latestVersion, type DocsVersion, withoutVersion } from '@docs/lib/versions';
import styles from './version-notice.module.css';

/** Says when a page isn't the latest published version: an older version, or the draft of the next one. */
export function VersionNotice({ version, path }: { version: DocsVersion; path: string }) {
  if (version.id === latestVersion.id) return null;
  const latest = `/docs/${latestVersion.id}${withoutVersion(path).slice('/docs'.length)}`;
  return (
    <p className={styles.notice} role="note">
      {version.status === 'draft'
        ? <>This is the draft of version {version.id}. It can still change. </>
        : <>You&apos;re reading version {version.id}. </>}
      The latest published version is <Link href={latest}>{latestVersion.id}</Link>.
    </p>
  );
}
