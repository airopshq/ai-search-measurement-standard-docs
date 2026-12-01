'use client';

import Link from 'next/link';
import type { ComponentProps } from 'react';
import { useDocsHref } from './docs-version';

/** next/link for docs links written without a version (see resolveDocsHref). */
export function DocsLink({ href, ...props }: Omit<ComponentProps<typeof Link>, 'href'> & { href: string }) {
  return <Link href={useDocsHref(href)} {...props} />;
}
