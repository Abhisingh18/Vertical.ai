import React from 'react';
import { BookOpen, X } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const CitationPanel = ({ activeCitation, onClose }) => {
    return (
        <div className="h-full border-l border-slate-200 bg-white flex flex-col">
            <div className="p-4 border-b border-slate-100 flex items-center justify-between">
                <h3 className="font-semibold text-slate-700 flex items-center gap-2">
                    <BookOpen size={16} />
                    Source Guide
                </h3>
                {activeCitation && (
                    <button onClick={onClose} className="p-1 hover:bg-slate-100 rounded-full text-slate-400">
                        <X size={16} />
                    </button>
                )}
            </div>

            <div className="flex-1 overflow-y-auto p-4">
                <AnimatePresence mode="wait">
                    {activeCitation ? (
                        <motion.div
                            key={activeCitation.paper_id}
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -10 }}
                            className="space-y-4"
                        >
                            <div className="bg-blue-50 border border-blue-100 p-4 rounded-xl">
                                <span className="text-xs font-bold text-blue-600 uppercase tracking-widest">Selected Source</span>
                                <h4 className="font-medium text-slate-900 mt-1 text-lg">{activeCitation.paper_id}</h4>
                            </div>

                            <div className="prose prose-sm prose-slate">
                                <h5 className="text-slate-500 text-xs uppercase font-bold mb-2">Relevant Excerpt</h5>
                                <p className="p-4 bg-slate-50 rounded-lg text-slate-700 leading-relaxed border-l-4 border-slate-300 italic">
                                    "{activeCitation.text_snippet}"
                                </p>
                            </div>

                            <div className="pt-4 border-t border-slate-100">
                                <p className="text-xs text-slate-400">Match Confidence: {(activeCitation.score * 100).toFixed(1)}%</p>
                            </div>
                        </motion.div>
                    ) : (
                        <div className="h-full flex flex-col items-center justify-center text-center text-slate-400 p-8 opacity-60">
                            <BookOpen size={48} strokeWidth={1} className="mb-4" />
                            <p className="text-sm font-medium">Select a citation to view details</p>
                        </div>
                    )}
                </AnimatePresence>
            </div>
        </div>
    );
};

export default CitationPanel;
