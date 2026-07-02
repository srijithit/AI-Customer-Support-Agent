"use client";

import { useState, useEffect } from "react";

export default function AdminAnalyticsPage() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const token = localStorage.getItem("token");
        const res = await fetch("http://localhost:8000/admin/analytics", {
          headers: { "Authorization": `Bearer ${token}` }
        });
        if (!res.ok) {
          throw new Error("Failed to load analytics or unauthorized");
        }
        const json = await res.json();
        setData(json);
      } catch (e: any) {
        setError(e.message);
      }
    };
    fetchAnalytics();
  }, []);

  if (error) return <div className="text-red-500">{error}</div>;
  if (!data) return <div className="text-gray-500 dark:text-gray-400">Loading analytics...</div>;

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-800 dark:text-white mb-6">Platform Analytics</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow border-t-4 border-blue-500">
          <h3 className="text-lg font-semibold text-gray-700 dark:text-gray-300">Total Users</h3>
          <p className="text-4xl font-bold text-gray-900 dark:text-white mt-2">{data.metrics.total_users}</p>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow border-t-4 border-green-500">
          <h3 className="text-lg font-semibold text-gray-700 dark:text-gray-300">Total Conversations</h3>
          <p className="text-4xl font-bold text-gray-900 dark:text-white mt-2">{data.metrics.total_conversations}</p>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow border-t-4 border-purple-500">
          <h3 className="text-lg font-semibold text-gray-700 dark:text-gray-300">Total Documents</h3>
          <p className="text-4xl font-bold text-gray-900 dark:text-white mt-2">{data.metrics.total_documents}</p>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow border-t-4 border-yellow-500">
          <h3 className="text-lg font-semibold text-gray-700 dark:text-gray-300">Total Messages</h3>
          <p className="text-4xl font-bold text-gray-900 dark:text-white mt-2">{data.metrics.total_messages}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow">
          <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">Document Status</h3>
          <ul className="space-y-2">
            {Object.keys(data.document_status).length === 0 && <li className="text-gray-500">No documents</li>}
            {Object.entries(data.document_status).map(([status, count]) => (
              <li key={status} className="flex justify-between items-center text-gray-700 dark:text-gray-300">
                <span className="capitalize">{status}</span>
                <span className="font-semibold bg-gray-100 dark:bg-gray-700 px-3 py-1 rounded-full">{String(count)}</span>
              </li>
            ))}
          </ul>
        </div>
        
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow">
          <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">Recent Users</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b dark:border-gray-700 text-gray-600 dark:text-gray-400">
                  <th className="pb-2">ID</th>
                  <th className="pb-2">Email</th>
                  <th className="pb-2">Role</th>
                </tr>
              </thead>
              <tbody>
                {data.recent_users.map((u: any) => (
                  <tr key={u.id} className="border-b dark:border-gray-700 last:border-0 text-gray-800 dark:text-gray-200">
                    <td className="py-3">{u.id}</td>
                    <td className="py-3">{u.email}</td>
                    <td className="py-3"><span className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-xs">{u.role}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
