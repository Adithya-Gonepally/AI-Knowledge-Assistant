import { useEffect, useRef, useState } from "react";

import Sidebar from "../components/Sidebar";
import ChatWindow from "../components/ChatWindow";
import DocumentPanel from "../components/DocumentPanel";

import {
  getDocuments,
  getConversations,
  createConversation,
  getMessages,
  askQuestion,
  uploadDocument,
  deleteDocument,
  renameConversation,
  deleteConversation,
} from "../services/api";

export default function Dashboard({ user, onLogout }) {
  const [documents, setDocuments] = useState([]);
  const [conversations, setConversations] = useState([]);
  const [activeConversation, setActiveConversation] = useState(null);

  const [messages, setMessages] = useState([]);
  const [sources, setSources] = useState({});
  const [question, setQuestion] = useState("");

  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [showDocuments, setShowDocuments] = useState(false);

  const [error, setError] = useState("");

  // Keeps track of the currently selected conversation immediately.
  const activeConversationRef = useRef(null);

  // Updates both the React state and the reference.
  const changeActiveConversation = (id) => {
    activeConversationRef.current = id;
    setActiveConversation(id);
  };

  // Load all conversations when the dashboard starts.
  useEffect(() => {
    let cancelled = false;

    const initializeWorkspace = async () => {
      try {
        const chats = await getConversations();

        if (!cancelled) {
          setConversations(Array.isArray(chats) ? chats : []);
        }
      } catch (err) {
        if (!cancelled) {
          setError("Unable to load your workspace. Please refresh.");
        }
      }
    };

    initializeWorkspace();

    return () => {
      cancelled = true;
    };
  }, []);

  // Select an existing conversation.
  const selectConversation = async (id) => {
    changeActiveConversation(id);

    setError("");
    setDocuments([]);
    setMessages([]);
    setSources({});
    setQuestion("");
    setShowDocuments(false);

    try {
      const [conversationMessages, conversationDocuments] = await Promise.all([
        getMessages(id),
        getDocuments(id),
      ]);

      // Ignore responses belonging to a previously selected conversation.
      if (activeConversationRef.current !== id) return;

      setMessages(conversationMessages);
      setDocuments(conversationDocuments);
    } catch (err) {
      if (activeConversationRef.current === id) {
        setError(
          err.response?.data?.detail || "Could not load this conversation.",
        );
      }
    }
  };

  // Create a new empty conversation.
  const newChat = async () => {
    setError("");

    try {
      const created = await createConversation("New conversation");

      setConversations((previous) => [created, ...previous]);

      changeActiveConversation(created.id);

      setDocuments([]);
      setMessages([]);
      setSources({});
      setQuestion("");
      setShowDocuments(false);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Could not create a conversation.",
      );
    }
  };

  // Send a question to the active conversation.
  const sendQuestion = async () => {
    const content = question.trim();
    const conversationId = activeConversationRef.current;

    if (!content || !conversationId || loading) return;

    setQuestion("");
    setError("");
    setLoading(true);

    const temporaryMessage = {
      id: `temp-${Date.now()}`,
      role: "user",
      content,
    };

    setMessages((previous) => [...previous, temporaryMessage]);

    try {
      const result = await askQuestion(conversationId, content);

      const updatedMessages = await getMessages(conversationId);

      if (activeConversationRef.current !== conversationId) return;

      setMessages(updatedMessages);

      const lastAssistantMessage = [...updatedMessages]
        .reverse()
        .find((message) => message.role === "assistant");

      if (lastAssistantMessage) {
        setSources((previous) => ({
          ...previous,
          [lastAssistantMessage.id]: result.sources || [],
        }));
      }
    } catch (err) {
      if (activeConversationRef.current === conversationId) {
        setMessages((previous) =>
          previous.filter((message) => message.id !== temporaryMessage.id),
        );

        setQuestion(content);

        setError(
          err.response?.data?.detail || "Something went wrong while asking.",
        );
      }
    } finally {
      setLoading(false);
    }
  };

  // Upload a PDF into the active conversation.
  const handleUpload = async (file) => {
    const conversationId = activeConversationRef.current;

    if (!conversationId) {
      setError("Create or select a conversation before uploading.");
      return false;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please select a PDF file.");
      return false;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("File size must not exceed 10 MB.");
      return false;
    }

    setUploading(true);
    setError("");

    try {
      await uploadDocument(file, conversationId);

      // Refresh only if the user is still in the conversation
      // where the PDF was uploaded.
      if (activeConversationRef.current === conversationId) {
        const updatedDocuments = await getDocuments(conversationId);

        if (activeConversationRef.current === conversationId) {
          setDocuments(updatedDocuments);
        }
      }

      return true;
    } catch (err) {
      if (activeConversationRef.current === conversationId) {
        setError(err.response?.data?.detail || "Document upload failed.");
      }

      return false;
    } finally {
      setUploading(false);
    }
  };

  // Delete a document from the active conversation.
  const handleDeleteDocument = async (id) => {
    const conversationId = activeConversationRef.current;

    if (!conversationId) return;

    if (!window.confirm("Delete this document and its processed content?")) {
      return;
    }

    setError("");

    try {
      await deleteDocument(id);

      if (activeConversationRef.current === conversationId) {
        const updatedDocuments = await getDocuments(conversationId);

        if (activeConversationRef.current === conversationId) {
          setDocuments(updatedDocuments);
        }
      }
    } catch (err) {
      if (activeConversationRef.current === conversationId) {
        setError(
          err.response?.data?.detail || "Could not delete the document.",
        );
      }
    }
  };

  // Rename a conversation.
  const handleRenameConversation = async (id, newTitle) => {
    const title = newTitle.trim();

    if (!title) {
      setError("Conversation name cannot be empty.");
      return;
    }

    try {
      await renameConversation(id, title);

      const chats = await getConversations();
      setConversations(Array.isArray(chats) ? chats : []);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Could not rename the conversation.",
      );
    }
  };

  // Delete an entire conversation.
  const handleDeleteConversation = async (id) => {
    if (
      !window.confirm(
        "Delete this conversation, all its messages, and its documents? This cannot be undone.",
      )
    ) {
      return;
    }

    setError("");

    try {
      await deleteConversation(id);

      setConversations((previous) =>
        previous.filter((conversation) => conversation.id !== id),
      );

      // Clear the workspace only if the deleted conversation
      // is still the currently selected one.
      if (activeConversationRef.current === id) {
        changeActiveConversation(null);

        setDocuments([]);
        setMessages([]);
        setSources({});
        setQuestion("");
        setShowDocuments(false);
      }
    } catch (err) {
      setError(
        err.response?.data?.detail || "Could not delete the conversation.",
      );
    }
  };

  return (
    <div className="h-screen w-screen overflow-hidden flex bg-[#0D0F15]">
      <Sidebar
        conversations={conversations}
        documents={documents}
        activeConversation={activeConversation}
        onNewChat={newChat}
        onSelectConversation={selectConversation}
        onShowDocuments={() => setShowDocuments(true)}
        onRenameConversation={handleRenameConversation}
        onDeleteConversation={handleDeleteConversation}
        onLogout={onLogout}
      />

      <div className="flex-1 min-w-0 flex flex-col">
        {error && (
          <div className="bg-red-500/10 border-b border-red-500/20 px-5 py-2 text-sm text-red-300">
            {error}

            <button onClick={() => setError("")} className="ml-3 underline">
              Dismiss
            </button>
          </div>
        )}

        <div className="flex-1 min-h-0 flex">
          <ChatWindow
            messages={messages}
            sources={sources}
            question={question}
            setQuestion={setQuestion}
            onSend={sendQuestion}
            onUpload={handleUpload}
            uploading={uploading}
            loading={loading}
            activeConversation={activeConversation}
          />

          {showDocuments && (
            <DocumentPanel
              documents={documents}
              onUpload={handleUpload}
              onDelete={handleDeleteDocument}
              onClose={() => setShowDocuments(false)}
              uploading={uploading}
            />
          )}
        </div>
      </div>
    </div>
  );
}
