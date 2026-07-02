"use client";

import { useState, useEffect } from "react";

export default function KnowledgeBasePage() {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [documents, setDocuments] = useState<any[]>([]);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    try {
      const token = localStorage.getItem("token");
      const res = await fetch("http://localhost:8000/documents/", {
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const token = localStorage.getItem("token");
      const res = await fetch("http://localhost:8000/documents/", {
        method: "POST",
        headers: { "Authorization": `Bearer ${token}` },
        body: formData,
      });

      if (res.ok) {
        setFile(null);
        fetchDocuments(); // Refresh list
      } else {
        alert("Upload failed.");
      }
    } catch (e) {
      console.error(e);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-800 dark:text-white mb-6">Knowledge Base</h1>
      
      <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow mb-8">
        <h2 className="text-xl font-semibold mb-4 text-gray-800 dark:text-white">Upload Document</h2>
        <form onSubmit={handleUpload} className="flex gap-4 items-center">
          <input 
            type="file" 
            onChange={(e) => setFile(e.target.files ? e.target.files[0] : null)}
            className="flex-1 block w-full text-sm text-gray-900 border border-gray-300 rounded-lg cursor-pointer bg-gray-50 dark:text-gray-400 focus:outline-none dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400"
            required 
          />
          <button 
            type="submit" 
            disabled={uploading || !file}
            className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
          >
            {uploading ? "Uploading..." : "Upload"}
          </button>
        </form>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-lg shadow overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-gray-100 dark:bg-gray-700">
              <th className="p-4 border-b border-gray-200 dark:border-gray-600 text-gray-800 dark:text-white font-medium">Title</th>
              <th className="p-4 border-b border-gray-200 dark:border-gray-600 text-gray-800 dark:text-white font-medium">Status</th>
              <th className="p-4 border-b border-gray-200 dark:border-gray-600 text-gray-800 dark:text-white font-medium">Uploaded At</th>
            </tr>
          </thead>
          <tbody>
            {documents.length === 0 && (
              <tr>
                <td colSpan={3} className="p-4 text-center text-gray-500">No documents found.</td>
              </tr>
            )}
            {documents.map(doc => (
              <tr key={doc.id} className="hover:bg-gray-50 dark:hover:bg-gray-750">
                <td className="p-4 border-b border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300">{doc.title}</td>
                <td className="p-4 border-b border-gray-200 dark:border-gray-700">
                  <span className={`px-2 py-1 rounded text-xs font-semibold
                    ${doc.status === 'indexed' ? 'bg-green-100 text-green-800' : 
                      doc.status === 'failed' ? 'bg-red-100 text-red-800' : 
                      'bg-yellow-100 text-yellow-800'}`}>
                    {doc.status}
                  </span>
                </td>
                <td className="p-4 border-b border-gray-200 dark:border-gray-700 text-gray-500 text-sm">
                  {new Date(doc.created_at).toLocaleString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
