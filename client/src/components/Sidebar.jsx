import { useState } from "react";
import {
  Plus,
  MessageSquare,
  FileText,
  LogOut,
  BookOpen,
  MoreHorizontal,
  Pencil,
  Trash2,
  Check,
  X,
} from "lucide-react";

export default function Sidebar({
  conversations = [],
  documents = [],
  activeConversation,
  onNewChat,
  onSelectConversation,
  onShowDocuments,
  onLogout,
  onRenameConversation,
  onDeleteConversation,
}) {
  const [menuOpenId, setMenuOpenId] = useState(null);
  const [editingId, setEditingId] = useState(null);
  const [editingTitle, setEditingTitle] = useState("");

  const startRename = (conversation) => {
    setEditingId(conversation.id);
    setEditingTitle(conversation.title);
    setMenuOpenId(null);
  };

  const saveRename = async (id) => {
    const title = editingTitle.trim();

    if (!title) return;

    if (title.length > 255) {
      alert("Conversation title cannot exceed 255 characters.");
      return;
    }

    await onRenameConversation?.(id, title);
    setEditingId(null);
    setEditingTitle("");
  };

  const cancelRename = () => {
    setEditingId(null);
    setEditingTitle("");
  };

  return (
    <aside className="flex h-full w-72 flex-col border-r border-gray-200 bg-gray-950 text-white">
      {/* Header */}
      <div className="flex items-center gap-3 border-b border-gray-800 px-5 py-5">
        <div className="rounded-lg bg-blue-600 p-2">
          <BookOpen size={21} />
        </div>

        <div>
          <h1 className="font-semibold">AI Knowledge</h1>
          <p className="text-xs text-gray-400">Your personal assistant</p>
        </div>
      </div>

      {/* New Chat */}
      <div className="p-4">
        <button
          onClick={onNewChat}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-3 text-sm font-medium transition hover:bg-blue-700"
        >
          <Plus size={18} />
          New Chat
        </button>
      </div>

      {/* Conversations */}
      <div className="flex-1 overflow-y-auto px-3">
        <p className="mb-3 px-2 text-xs font-semibold uppercase tracking-wider text-gray-500">
          Conversations
        </p>

        {conversations.length === 0 ? (
          <p className="px-2 py-3 text-sm text-gray-500">
            No conversations yet
          </p>
        ) : (
          <div className="space-y-1">
            {conversations.map((conversation) => {
              const isActive = activeConversation === conversation.id;
              const isEditing = editingId === conversation.id;

              return (
                <div
                  key={conversation.id}
                  className={`group relative flex items-center rounded-lg ${
                    isActive ? "bg-gray-800" : "hover:bg-gray-900"
                  }`}
                >
                  {isEditing ? (
                    <div className="flex w-full items-center gap-1 px-2 py-2">
                      <input
                        autoFocus
                        value={editingTitle}
                        maxLength={255}
                        onChange={(e) => setEditingTitle(e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === "Enter") saveRename(conversation.id);
                          if (e.key === "Escape") cancelRename();
                        }}
                        className="min-w-0 flex-1 rounded bg-gray-700 px-2 py-1 text-sm text-white outline-none focus:ring-1 focus:ring-blue-500"
                      />

                      <button
                        onClick={() => saveRename(conversation.id)}
                        title="Save"
                        className="rounded p-1 text-green-400 hover:bg-gray-700"
                      >
                        <Check size={16} />
                      </button>

                      <button
                        onClick={cancelRename}
                        title="Cancel"
                        className="rounded p-1 text-gray-400 hover:bg-gray-700"
                      >
                        <X size={16} />
                      </button>
                    </div>
                  ) : (
                    <>
                      <button
                        onClick={() => onSelectConversation(conversation.id)}
                        className="flex min-w-0 flex-1 items-center gap-3 px-3 py-3 text-left"
                      >
                        <MessageSquare
                          size={17}
                          className="shrink-0 text-gray-400"
                        />

                        <span className="truncate text-sm">
                          {conversation.title}
                        </span>
                      </button>

                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setMenuOpenId(
                            menuOpenId === conversation.id
                              ? null
                              : conversation.id,
                          );
                        }}
                        title="Conversation options"
                        className="mr-2 rounded p-1.5 text-gray-400 opacity-0 transition hover:bg-gray-700 hover:text-white group-hover:opacity-100"
                      >
                        <MoreHorizontal size={18} />
                      </button>

                      {menuOpenId === conversation.id && (
                        <div className="absolute right-2 top-10 z-20 w-36 rounded-lg border border-gray-700 bg-gray-800 p-1 shadow-xl">
                          <button
                            onClick={() => startRename(conversation)}
                            className="flex w-full items-center gap-2 rounded px-3 py-2 text-left text-sm hover:bg-gray-700"
                          >
                            <Pencil size={15} />
                            Rename
                          </button>

                          <button
                            onClick={() => {
                              setMenuOpenId(null);
                              onDeleteConversation?.(conversation.id);
                            }}
                            className="flex w-full items-center gap-2 rounded px-3 py-2 text-left text-sm text-red-400 hover:bg-gray-700"
                          >
                            <Trash2 size={15} />
                            Delete
                          </button>
                        </div>
                      )}
                    </>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Documents */}
      <div className="border-t border-gray-800 p-3">
        <button
          onClick={onShowDocuments}
          className="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm text-gray-300 transition hover:bg-gray-900 hover:text-white"
        >
          <FileText size={18} />
          <span>Documents ({documents.length})</span>
        </button>
      </div>

      {/* Logout */}
      <div className="border-t border-gray-800 p-3">
        <button
          onClick={onLogout}
          className="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-sm text-gray-300 transition hover:bg-gray-900 hover:text-white"
        >
          <LogOut size={18} />
          Logout
        </button>
      </div>
    </aside>
  );
}
