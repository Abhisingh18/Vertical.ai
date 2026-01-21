import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Plus, BookOpen, Clock, MoreVertical, Trash2 } from 'lucide-react';
import { listNotebooks, createNotebook, deleteNotebook } from '../api';
import TopNav from '../components/TopNav';

const Dashboard = () => {
    const [notebooks, setNotebooks] = useState([]);
    const [isCreating, setIsCreating] = useState(false);
    const [newNotebookName, setNewNotebookName] = useState('');
    const navigate = useNavigate();

    useEffect(() => {
        loadNotebooks();
    }, []);

    const loadNotebooks = async () => {
        try {
            const data = await listNotebooks();
            setNotebooks(data);
        } catch (error) {
            console.error("Failed to load notebooks", error);
        }
    };

    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleCreate = async (e) => {
        e.preventDefault();
        if (!newNotebookName.trim()) return;

        setIsSubmitting(true);
        try {
            const newNb = await createNotebook(newNotebookName, "Vertical.ai Notebook");
            if (newNb && newNb.id) {
                // Success: Navigate
                setNewNotebookName('');
                setIsCreating(false); // Close modal properly before nav (optional but cleaner)
                navigate(`/notebook/${newNb.id}`);
            } else {
                throw new Error("Invalid response from server");
            }
        } catch (error) {
            console.error("Failed to create notebook", error);
            alert("Failed to create notebook. Please try again.");
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleDelete = async (id, name) => {
        if (window.confirm(`Are you sure you want to delete "${name}"? This action cannot be undone.`)) {
            try {
                await deleteNotebook(id);
                setNotebooks(prev => prev.filter(n => n.id !== id));
            } catch (error) {
                console.error("Failed to delete notebook", error);
                alert("Failed to delete notebook");
            }
        }
    };

    return (
        <div className="min-h-screen bg-[#f8f9fa] pt-14 text-slate-900 font-sans">
            <TopNav />

            {/* ... (rest of component) ... */}

            {/* Create Modal */}
            {isCreating && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4 animate-in fade-in duration-200">
                    <div className="bg-white rounded-xl shadow-xl w-full max-w-md p-6">
                        <h2 className="text-lg font-bold mb-4">Create New Notebook</h2>
                        <form onSubmit={handleCreate}>
                            <input
                                autoFocus
                                type="text"
                                placeholder="Notebook Name (e.g. Q4 Research)"
                                className="w-full border border-slate-300 rounded-lg px-4 py-2 mb-4 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                value={newNotebookName}
                                onChange={e => setNewNotebookName(e.target.value)}
                                disabled={isSubmitting}
                            />
                            <div className="flex justify-end gap-2">
                                <button
                                    type="button"
                                    onClick={() => setIsCreating(false)}
                                    className="px-4 py-2 text-slate-600 hover:bg-slate-100 rounded-lg"
                                    disabled={isSubmitting}
                                >
                                    Cancel
                                </button>
                                <button
                                    type="submit"
                                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center gap-2"
                                    disabled={!newNotebookName || isSubmitting}
                                >
                                    {isSubmitting && <Plus size={16} className="animate-spin" />}
                                    {isSubmitting ? 'Creating...' : 'Create'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Header & Create Button */}
            <div className="max-w-7xl mx-auto px-6 mb-8 flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold text-slate-800">My Notebooks</h1>
                    <p className="text-slate-500 mt-1">Manage your research projects and documents</p>
                </div>
                <button
                    onClick={() => setIsCreating(true)}
                    className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-5 py-2.5 rounded-xl font-medium transition-all shadow-sm hover:shadow-md active:scale-95"
                >
                    <Plus size={20} />
                    Create New Notebook
                </button>
            </div>

            {/* Grid */}
            <div className="max-w-7xl mx-auto px-6 grid grid-cols-1 md:grid-cols-3 gap-6">
                {notebooks.map(nb => (
                    <Link
                        to={`/notebook/${nb.id}`}
                        key={nb.id}
                        className="bg-white p-6 rounded-2xl border border-slate-200 hover:border-blue-400 hover:shadow-md transition-all group relative"
                    >
                        <div className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity">
                            <button
                                onClick={(e) => {
                                    e.preventDefault();
                                    handleDelete(nb.id, nb.name);
                                }}
                                className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-full transition-colors"
                                title="Delete Notebook"
                            >
                                <Trash2 size={18} />
                            </button>
                        </div>

                        <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-blue-50 to-indigo-50 flex items-center justify-center mb-4 text-blue-600 group-hover:scale-110 transition-transform">
                            <BookOpen size={24} />
                        </div>
                        <h3 className="font-semibold text-lg text-slate-800 mb-1">{nb.name}</h3>
                        <div className="flex items-center gap-1 text-xs text-slate-400 mt-4">
                            <Clock size={12} />
                            <span>Created recently</span>
                        </div>
                    </Link>
                ))}

                {notebooks.length === 0 && !isCreating && (
                    <div className="col-span-full text-center py-20 text-slate-400">
                        <div className="mb-4 flex justify-center">
                            <BookOpen size={48} className="text-slate-200" />
                        </div>
                        <p>No notebooks yet. <button onClick={() => setIsCreating(true)} className="text-blue-600 hover:underline font-medium">Create one</button> to get started.</p>
                    </div>
                )}
            </div>
        </div>

    );
};

export default Dashboard;
