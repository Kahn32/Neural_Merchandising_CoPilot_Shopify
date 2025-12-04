import React, { useState, useEffect } from 'react';
import Head from 'next/head';
import Card from '../components/Card';
import LineChart from '../components/Chart';
import styles from '../styles/Home.module.css';
import axios from 'axios';

// Mock data for chart until we have real historical data endpoint
const mockChartData = {
    labels: ['10:00', '10:05', '10:10', '10:15', '10:20', '10:25'],
    datasets: [
        {
            label: 'Failed Searches',
            data: [12, 19, 3, 5, 2, 3],
            borderColor: 'rgb(255, 99, 132)',
            backgroundColor: 'rgba(255, 99, 132, 0.5)',
        },
    ],
};

export default function Dashboard() {
    const [failedCount, setFailedCount] = useState<number>(0);
    const [topClusters, setTopClusters] = useState<any[]>([]);

    useEffect(() => {
        // Initial fetch
        const fetchData = async () => {
            try {
                // In production, use environment variable for API URL
                const res = await axios.get('http://localhost:8000/api/realtime-gaps');
                setFailedCount(res.data.failed_search_count);
                setTopClusters(res.data.top_clusters);
            } catch (error) {
                console.error("Error fetching data", error);
            }
        };
        fetchData();

        // Setup WebSocket connection
        const ws = new WebSocket('ws://localhost:8000/ws');

        ws.onopen = () => {
            console.log('WebSocket connected');
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === 'failed_search_increment') {
                fetchData(); // Refresh data when notified
            }
        };

        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };

        ws.onclose = () => {
            console.log('WebSocket disconnected');
        };

        return () => {
            ws.close();
        };
    }, []);

    return (
        <>
            <Head>
                <title>Dashboard | Neural Merchandising</title>
            </Head>
            <main className={styles.main}>
                <div className="w-full max-w-6xl p-6">
                    <header className="flex justify-between items-center mb-8">
                        <h1 className="text-3xl font-bold">Live Dashboard</h1>
                        <div className="flex gap-4">
                            <span className="px-3 py-1 bg-green-500/20 text-green-400 rounded-full text-sm border border-green-500/30">
                                System Online
                            </span>
                        </div>
                    </header>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                        <Card title="Failed Searches (Live)">
                            <div className="text-5xl font-bold text-red-400">{failedCount}</div>
                            <p className="text-sm mt-2 opacity-60">Total unfulfilled intents</p>
                        </Card>

                        <Card title="Active Gaps">
                            <div className="text-5xl font-bold text-yellow-400">{topClusters.length}</div>
                            <p className="text-sm mt-2 opacity-60">Clusters identified {'>'} 50 queries</p>
                        </Card>

                        <Card title="Est. Lost Revenue">
                            <div className="text-5xl font-bold text-green-400">$12,450</div>
                            <p className="text-sm mt-2 opacity-60">Projected daily loss</p>
                        </Card>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                        <Card title="Search Failure Trend">
                            <LineChart data={mockChartData} />
                        </Card>

                        <Card title="Top Detected Gaps">
                            <div className="overflow-x-auto">
                                <table className="w-full text-left text-sm">
                                    <thead>
                                        <tr className="border-b border-white/10">
                                            <th className="pb-2">Cluster ID</th>
                                            <th className="pb-2">Size</th>
                                            <th className="pb-2">Action</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {topClusters.length > 0 ? (
                                            topClusters.map((cluster: any) => (
                                                <tr key={cluster.id} className="border-b border-white/5 hover:bg-white/5">
                                                    <td className="py-3 font-mono text-xs">{cluster.cluster_id}</td>
                                                    <td className="py-3">{cluster.size}</td>
                                                    <td className="py-3">
                                                        <a href={`/gap/${cluster.cluster_id}`} className="text-blue-400 hover:text-blue-300">
                                                            View Brief →
                                                        </a>
                                                    </td>
                                                </tr>
                                            ))
                                        ) : (
                                            <tr>
                                                <td colSpan={3} className="py-4 text-center opacity-50">No gaps detected yet...</td>
                                            </tr>
                                        )}
                                    </tbody>
                                </table>
                            </div>
                        </Card>
                    </div>
                </div>
            </main>
        </>
    );
}
