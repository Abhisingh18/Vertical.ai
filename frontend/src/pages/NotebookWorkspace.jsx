import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import DocumentsPanel from '../components/DocumentsPanel';
import SourceGuide from '../components/SourceGuide';
import Notebook from '../components/Notebook';
import MindMapModal from '../components/MindMapModal';
import TopNav from '../components/TopNav';
import { querySystem, getNotebook, getNotebookChat, getNotebookDocuments, generateTable, generateReport } from '../api';
import NotesEditor from '../components/NotesEditor';
import AudioPlayerModal from '../components/AudioPlayerModal';
import SlideDeckModal from '../components/SlideDeckModal';
import QuizModal from '../components/QuizModal';
import FlashcardModal from '../components/FlashcardModal';
import InfographicModal from '../components/InfographicModal';
import DataTableModal from '../components/DataTableModal';
import ReportSelectionModal from '../components/ReportSelectionModal';
import ReportViewerModal from '../components/ReportViewerModal';


const NotebookWorkspace = () => {
    const { notebookId } = useParams();
    const [notebook, setNotebook] = useState(null);
    const [documents, setDocuments] = useState([]);
    const [activeCitation, setActiveCitation] = useState(null);
    const [isMindMapOpen, setIsMindMapOpen] = useState(false);
    const [mindMapData, setMindMapData] = useState(null);

    // Audio State
    const [isAudioModalOpen, setIsAudioModalOpen] = useState(false);
    const [audioScript, setAudioScript] = useState("");

    // Slides State
    const [isSlideDeckOpen, setIsSlideDeckOpen] = useState(false);

    // Quiz State
    const [isQuizOpen, setIsQuizOpen] = useState(false);

    // Flashcard State
    const [isFlashcardOpen, setIsFlashcardOpen] = useState(false);

    // Infographic State
    const [isInfographicOpen, setIsInfographicOpen] = useState(false);
    const [isTableOpen, setIsTableOpen] = useState(false);
    const [tableData, setTableData] = useState(null);

    // Report State
    const [isReportSelectionOpen, setIsReportSelectionOpen] = useState(false);
    const [isReportViewerOpen, setIsReportViewerOpen] = useState(false);
    const [reportData, setReportData] = useState(null);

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
                            } else if (toolId === 'audio') {
                                setAudioScript(content);
                                setIsAudioModalOpen(true);
                                // Also add request to history for context
                                addMessage({
                                    role: 'assistant',
                                    content: "**Audio Overview Script Generated**\n\n(Click 'Audio Overview' in tools to regenerate if needed, or check the popup)",
                                    citations: []
                                });
                            } else if (toolId === 'slides') {
                                setIsSlideDeckOpen(true);
                                addMessage({
                                    role: 'assistant',
                                    content: "**Slide Deck Generation Started...**",
                                    citations: []
                                });
                            } else if (toolId === 'quiz') {
                                setIsQuizOpen(true);
                                addMessage({
                                    role: 'assistant',
                                    content: "**Quiz Setup Started...**",
                                    citations: []
                                });
                            } else if (toolId === 'flashcards') {
                                setIsFlashcardOpen(true);
                                addMessage({
                                    role: 'assistant',
                                    content: "**Flashcard Session Started...**",
                                    citations: []
                                });
                            } else if (toolId === 'infographic') {
                                setIsInfographicOpen(true);
                                addMessage({
                                    role: 'assistant',
                                    content: "**Infographic Generation Started...**",
                                    citations: []
                                });
                            } else if (toolId === 'table') {
                                try {
                                    const prompt = messages[messages.length - 1]?.content || "Compare key concepts";
                                    // Optimistic UI update
                                    addMessage({
                                        role: 'assistant',
                                        content: "**Table Generation Started...**",
                                        citations: []
                                    });
                                    generateTable(notebookId, prompt).then(data => {
                                        setTableData(data);
                                        setIsTableOpen(true);
                                    }).catch(err => {
                                        console.error("Table Error:", err);
                                        addMessage({ role: 'assistant', content: "Failed to generate table." });
                                    });
                                } catch (e) {
                                    console.error("Table Error:", e);
                                }
                            } else if (toolId === 'reports') {
                                setIsReportSelectionOpen(true);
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

            <AudioPlayerModal
                isOpen={isAudioModalOpen}
                onClose={() => setIsAudioModalOpen(false)}
                script={audioScript}
            />

            <SlideDeckModal
                isOpen={isSlideDeckOpen}
                onClose={() => setIsSlideDeckOpen(false)}
                notebookId={notebookId}
            />

            <QuizModal
                isOpen={isQuizOpen}
                onClose={() => setIsQuizOpen(false)}
                notebookId={notebookId}
            />

            <FlashcardModal
                isOpen={isFlashcardOpen}
                onClose={() => setIsFlashcardOpen(false)}
                notebookId={notebookId}
            />

            <InfographicModal
                isOpen={isInfographicOpen}
                onClose={() => setIsInfographicOpen(false)}
                notebookId={notebookId}
            />
            <DataTableModal
                isOpen={isTableOpen}
                onClose={() => setIsTableOpen(false)}
                data={tableData}
            />

            <ReportSelectionModal
                isOpen={isReportSelectionOpen}
                onClose={() => setIsReportSelectionOpen(false)}
                onSelect={(type) => {
                    setIsReportSelectionOpen(false);
                    // Optimistic UI
                    addMessage({
                        role: 'assistant',
                        content: "**Generating Report...**\nPlanning structure and writing content based on your sources.",
                        citations: []
                    });
                    generateReport(notebookId, type).then(data => {
                        setReportData(data);
                        setIsReportViewerOpen(true);
                        addMessage({
                            role: 'assistant',
                            content: `**Report Generated: ${data.title}**\n(Click 'Reports' if you closed the viewer)`,
                            citations: []
                        });
                    }).catch(err => {
                        console.error("Report Error:", err);
                        addMessage({ role: 'assistant', content: "Failed to generate report." });
                    });
                }}
            />

            <ReportViewerModal
                isOpen={isReportViewerOpen}
                onClose={() => setIsReportViewerOpen(false)}
                data={reportData}
            />
        </div>
    );
};

export default NotebookWorkspace;
