import React from 'react';
import Head from 'next/head';
import styles from '../styles/Home.module.css';

export default function Home() {
    return (
        <>
            <Head>
                <title>Shopify Neural Merchandising Co‑Pilot</title>
                <meta name="description" content="Real‑time AI‑driven merchandising insights for Shopify stores." />
                <meta name="viewport" content="width=device-width, initial-scale=1" />
            </Head>
            <main className={styles.main}>
                <section className={styles.hero}>
                    <h1 className={styles.title}>Shopify Neural Merchandising Co‑Pilot</h1>
                    <p className={styles.description}>
                        Real‑time detection of missed search opportunities &amp; AI‑generated product briefs.
                    </p>
                </section>
            </main>
        </>
    );
}
