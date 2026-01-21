import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import DocumentsPanel from '../components/DocumentsPanel';
import SourceGuide from '../components/SourceGuide';
import Notebook from '../components/Notebook';
import MindMapModal from '../components/MindMapModal';
import TopNav from '../components/TopNav';
import { querySystem, getNotebook, getNotebookChat, getNotebookDocuments } from '../api';

import NotesEditor from '../components/NotesEditor';

const NotebookWorkspace = () => {
    const { notebookId } = useParams();
    const [notebook, setNotebook] = useState(null);
    const [documents, setDocuments] = useState([]);
    const [activeCitation, setActiveCitation] = useState(null);
    const [isMindMapOpen, setIsMindMapOpen] = useState(false);
    const [mindMapData, setMindMapData] = useState(null);
    const [activeTab, setActiveTab] = useState('chat');

    const [messages, setMessages] = useState([]);

    useEffect(() => {
        if (notebookId) {
            loadNotebookData();
        }
    }, [notebookId]);

    const loadNotebookData = async () => {
        try {
            const nb = await getNotebook(notebookId);
            setNotebook(nb);

            const docs = await getNotebookDocuments(notebookId);
            setDocuments(docs);

            const history = await getNotebookChat(notebookId);
            if (history && history.length > 0) {
                setMessages(history);
            } else {
                setMessages([{
                    role: 'assistant',
                    content: `# ${nb.name}\n\nWelcome to Vertical.ai. Upload papers to the left to get started.`
                }]);
            }
        } catch (error) {
            console.error("Failed to load notebook data", error);
        }
    };

    const addMessage = (msg) => setMessages(prev => [...prev, msg]);

    return (
        <div className="h-screen w-screen overflow-hidden bg-[#f8f9fa] flex flex-col font-sans text-slate-900">
            <TopNav
                notebookName={notebook ? notebook.name : 'Loading...'}
                activeTab={activeTab}
                onTabChange={setActiveTab}
            />

            <div className="flex-1 flex overflow-hidden pt-14">
                {/* LEFT: Documents Panel */}
                <div className="w-[280px] shrink-0 h-full">
                    <DocumentsPanel
                        documents={documents}
                        setDocuments={setDocuments}
                        notebookId={notebookId}
                    />
                </div>

                {/* CENTER: Notebook Area (Chat or Notes) */}
                <div className="flex-1 h-full min-w-0 relative shadow-sm z-10 bg-white">
                    {activeTab === 'chat' ? (
                        <Notebook
                            messages={messages}
                            setMessages={setMessages}
                            onCitationClick={setActiveCitation}
                            notebookId={notebookId}
                        />
                    ) : (
                        <NotesEditor />
                    )}
                </div>

                {/* RIGHT: Source Guide (Tools + Citations) */}
                <div className="w-[320px] shrink-0 h-full border-l border-slate-200 bg-white">
                    <SourceGuide
                        activeCitation={activeCitation}
                        onCloseCitation={() => setActiveCitation(null)}
                        onGenerate={(toolId, content) => {
                            if (toolId === 'mind_map') {
                                setMindMapData(content);
                                setIsMindMapOpen(true);
                            } else {
                                addMessage({
                                    role: 'assistant',
                                    content: content,
                                    citations: []
                                });
                            }
                        }}
                        notebookId={notebookId}
                    />
                </div>
            </div>

            <MindMapModal
                isOpen={isMindMapOpen}
                onClose={() => setIsMindMapOpen(false)}
                data={mindMapData}
                onExplainNode={(label) => {
                    const msg = { role: 'user', content: `Explain the concept of "${label}" from the paper.` };
                    addMessage(msg);
                    querySystem(msg.content, notebookId).then(res => {
                        addMessage({
                            role: 'assistant',
                            content: res.answer,
                            citations: res.citations
                        });
                    });
                    // MindMap remains open
                }}
            />
        </div>
    );
};

export default NotebookWorkspace;
