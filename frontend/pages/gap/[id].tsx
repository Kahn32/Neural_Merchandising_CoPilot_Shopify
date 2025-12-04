import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Head from 'next/head';
import Card from '../../components/Card';
import styles from '../../styles/Home.module.css';
import axios from 'axios';

export default function GapDetail() {
    const router = useRouter();
    const { id } = router.query;
    const [gapData, setGapData] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!id) return;

        const fetchData = async () => {
            try {
                const res = await axios.get(`http://localhost:8000/api/gap/${id}`);
                setGapData(res.data);
            } catch (error) {
                console.error("Error fetching gap detail", error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, [id]);

    if (loading) return <div className={styles.main}>Loading...</div>;
    if (!gapData) return <div className={styles.main}>Gap not found</div>;

    const { cluster, brief } = gapData;

    return (
        <>
            <Head>
                <title>Gap Detail | {id}</title>
            </Head>
            <main className={styles.main}>
                <div className="w-full max-w-4xl p-6">
                    <button onClick={() => router.back()} className="mb-6 text-white/60 hover:text-white">
                        &larr; Back to Dashboard
                    </button>

                    <header className="mb-8">
                        <h1 className="text-3xl font-bold mb-2">Gap Analysis: {id}</h1>
                        <div className="flex gap-4 text-sm text-white/60">
                            <span>Size: {cluster.size} queries</span>
                            <span>Detected: {new Date(cluster.created_at).toLocaleDateString()}</span>
                        </div>
                    </header>

                    <div className="grid grid-cols-1 gap-8">
                        {brief ? (
                            <Card title="AI-Generated Product Brief" className="bg-gradient-to-br from-indigo-900/50 to-purple-900/50">
                                <div className="space-y-6">
                                    <div>
                                        <h2 className="text-2xl font-bold text-white mb-2">{brief.product_name}</h2>
                                        <p className="text-lg text-white/80 italic">{brief.description}</p>
                                    </div>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="bg-black/20 p-4 rounded-lg">
                                            <span className="block text-xs uppercase tracking-wider opacity-50">Suggested Price</span>
                                            <span className="text-xl font-mono text-green-400">{brief.suggested_price}</span>
                                        </div>
                                        <div className="bg-black/20 p-4 rounded-lg">
                                            <span className="block text-xs uppercase tracking-wider opacity-50">Est. Lost Revenue</span>
                                            <span className="text-xl font-mono text-red-400">${brief.estimated_lost_revenue}</span>
                                        </div>
                                    </div>

                                    <div>
                                        <h3 className="font-semibold mb-2 text-white/90">Key Features</h3>
                                        <ul className="list-disc list-inside space-y-1 text-white/80">
                                            {brief.key_features.map((feature: string, i: number) => (
                                                <li key={i}>{feature}</li>
                                            ))}
                                        </ul>
                                    </div>

                                    <div className="pt-4 border-t border-white/10 flex justify-end">
                                        <button className="bg-white text-black px-6 py-2 rounded-full font-semibold hover:bg-gray-200 transition">
                                            Approve & Create Product
                                        </button>
                                    </div>
                                </div>
                            </Card>
                        ) : (
                            <Card title="Product Brief Pending">
                                <p>The AI is currently analyzing this gap to generate a product brief...</p>
                                <button
                                    className="mt-4 px-4 py-2 bg-blue-600 rounded hover:bg-blue-500"
                                    onClick={async () => {
                                        // Trigger generation manually (mock)
                                        alert("Triggering generation...");
                                    }}
                                >
                                    Generate Brief Now
                                </button>
                            </Card>
                        )}

                        <Card title="Representative Queries">
                            <div className="flex flex-wrap gap-2">
                                {cluster.representative_queries.map((q: string, i: number) => (
                                    <span key={i} className="px-3 py-1 bg-white/5 rounded-full text-sm border border-white/10">
                                        "{q}"
                                    </span>
                                ))}
                            </div>
                        </Card>
                    </div>
                </div>
            </main>
        </>
    );
}
