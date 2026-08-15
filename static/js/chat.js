/**
 * AI Chat Dashboard Core Application JS
 */

document.addEventListener('DOMContentLoaded', () => {
    // Configure Marked.js for Markdown Rendering
    if (window.marked) {
        marked.setOptions({
            highlight: function(code, lang) {
                if (lang && hljs.getLanguage(lang)) {
                    try {
                        return hljs.highlight(code, { language: lang }).value;
                    } catch (e) {}
                }
                return hljs.highlightAuto(code).value;
            },
            breaks: true
        });
    }

    ChatApp.init();
});

const ChatApp = {
    currentConvId: null,
    conversations: [],
    speechRecognition: null,
    isRecording: false,

    init() {
        this.bindDOM();
        this.checkAuthStatus();
        this.loadConversations();
        this.initVoiceInput();
        this.bindEvents();
    },

    bindDOM() {
        this.sidebar = document.getElementById('sidebar');
        this.sidebarBackdrop = document.getElementById('sidebar-backdrop');
        this.sidebarToggleBtn = document.getElementById('sidebar-toggle-btn');
        this.closeSidebarBtn = document.getElementById('close-sidebar-btn');

        this.newChatBtn = document.getElementById('new-chat-btn');
        this.searchInput = document.getElementById('search-input');
        this.searchClearBtn = document.getElementById('search-clear-btn');
        this.historyList = document.getElementById('history-list');
        this.historyLoading = document.getElementById('history-loading');
        this.historyEmpty = document.getElementById('history-empty');

        this.currentChatTitle = document.getElementById('current-chat-title');
        this.exportChatBtn = document.getElementById('export-chat-btn');
        this.renameChatBtn = document.getElementById('rename-chat-btn');
        this.deleteChatBtn = document.getElementById('delete-chat-btn');

        this.welcomeScreen = document.getElementById('welcome-screen');
        this.messagesContainer = document.getElementById('chat-messages-container');
        this.messagesList = document.getElementById('messages-list');
        this.typingIndicator = document.getElementById('typing-indicator');

        this.userInput = document.getElementById('user-input');
        this.sendBtn = document.getElementById('send-btn');
        this.voiceBtn = document.getElementById('voice-btn');
        this.charCounter = document.getElementById('char-counter');

        this.userDisplayName = document.getElementById('user-display-name');
        this.userStatusText = document.getElementById('user-status-text');
        this.authActionBtn = document.getElementById('auth-action-btn');
    },

    async checkAuthStatus() {
        const res = await fetchAPI('/api/auth/me');
        if (res.success && res.data && res.data.authenticated) {
            const user = res.data.user;
            this.userDisplayName.textContent = user.username;
            this.userStatusText.textContent = user.email;
            this.authActionBtn.title = "Logout Account";
            this.authActionBtn.href = "#";
            this.authActionBtn.innerHTML = '<i class="fa-solid fa-right-from-bracket"></i>';
            this.authActionBtn.addEventListener('click', async (e) => {
                e.preventDefault();
                await fetchAPI('/api/auth/logout', { method: 'POST' });
                showToast('Logged out successfully', 'info');
                setTimeout(() => window.location.reload(), 800);
            });
        }
    },

    bindEvents() {
        // Mobile Sidebar Drawer toggles
        this.sidebarToggleBtn?.addEventListener('click', () => this.openSidebar());
        this.closeSidebarBtn?.addEventListener('click', () => this.closeSidebar());
        this.sidebarBackdrop?.addEventListener('click', () => this.closeSidebar());

        // New Chat
        this.newChatBtn?.addEventListener('click', () => this.startNewChat());

        // Input textarea auto-resize & key bindings
        this.userInput?.addEventListener('input', () => {
            this.adjustInputHeight();
            this.updateCharCounter();
            this.toggleSendButton();
        });

        this.userInput?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSendMessage();
            }
        });

        this.sendBtn?.addEventListener('click', () => this.handleSendMessage());

        // Welcome Prompt Cards
        document.querySelectorAll('.prompt-card').forEach(card => {
            card.addEventListener('click', () => {
                const prompt = card.getAttribute('data-prompt');
                if (prompt) {
                    this.userInput.value = prompt;
                    this.adjustInputHeight();
                    this.updateCharCounter();
                    this.toggleSendButton();
                    this.handleSendMessage();
                }
            });
        });

        // Search Input
        this.searchInput?.addEventListener('input', (e) => {
            const query = e.target.value.trim();
            if (query.length > 0) {
                this.searchClearBtn.classList.remove('hidden');
                this.performSearch(query);
            } else {
                this.searchClearBtn.classList.add('hidden');
                this.loadConversations();
            }
        });

        this.searchClearBtn?.addEventListener('click', () => {
            this.searchInput.value = '';
            this.searchClearBtn.classList.add('hidden');
            this.loadConversations();
        });

        // Export Chat
        this.exportChatBtn?.addEventListener('click', () => this.exportChat());

        // Modals Setup (Rename, Delete, Settings)
        this.renameChatBtn?.addEventListener('click', () => this.openRenameModal());
        this.deleteChatBtn?.addEventListener('click', () => this.openDeleteModal());
        document.getElementById('settings-btn')?.addEventListener('click', () => {
            document.getElementById('settings-modal').classList.remove('hidden');
        });

        document.querySelectorAll('.modal-close-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const modalId = btn.getAttribute('data-modal');
                document.getElementById(modalId)?.classList.add('hidden');
            });
        });

        document.getElementById('save-rename-btn')?.addEventListener('click', () => this.saveRename());
        document.getElementById('confirm-delete-btn')?.addEventListener('click', () => this.confirmDelete());
    },

    openSidebar() {
        this.sidebar.classList.add('open');
        this.sidebarBackdrop.classList.add('show');
    },

    closeSidebar() {
        this.sidebar.classList.remove('open');
        this.sidebarBackdrop.classList.remove('show');
    },

    adjustInputHeight() {
        this.userInput.style.height = 'auto';
        this.userInput.style.height = (this.userInput.scrollHeight) + 'px';
    },

    updateCharCounter() {
        const count = this.userInput.value.length;
        this.charCounter.textContent = `${count}/3000`;
    },

    toggleSendButton() {
        const hasText = this.userInput.value.trim().length > 0;
        this.sendBtn.disabled = !hasText;
    },

    // Load Conversations List from API
    async loadConversations() {
        this.historyLoading.classList.remove('hidden');
        this.historyEmpty.classList.add('hidden');
        this.historyList.innerHTML = '';

        const res = await fetchAPI('/api/conversations');
        this.historyLoading.classList.add('hidden');

        if (res.success && Array.isArray(res.data)) {
            this.conversations = res.data;
            if (this.conversations.length === 0) {
                this.historyEmpty.classList.remove('hidden');
            } else {
                this.renderHistoryItems(this.conversations);
            }
        }
    },

    renderHistoryItems(convs) {
        this.historyList.innerHTML = '';
        convs.forEach(conv => {
            const item = document.createElement('a');
            item.className = `history-item ${conv.id === this.currentConvId ? 'active' : ''}`;
            item.dataset.id = conv.id;
            item.innerHTML = `
                <div class="history-item-left">
                    <i class="fa-regular fa-message"></i>
                    <span class="history-item-title">${escapeHtml(conv.title)}</span>
                </div>
                <div class="history-item-actions">
                    <i class="fa-solid fa-trash-can history-action-icon delete" title="Delete" data-id="${conv.id}"></i>
                </div>
            `;

            item.addEventListener('click', (e) => {
                if (e.target.classList.contains('delete')) {
                    e.stopPropagation();
                    this.currentConvId = conv.id;
                    this.openDeleteModal();
                    return;
                }
                this.selectConversation(conv.id);
            });

            this.historyList.appendChild(item);
        });
    },

    async selectConversation(convId) {
        this.currentConvId = convId;
        this.closeSidebar();
        
        // Highlight in sidebar
        document.querySelectorAll('.history-item').forEach(el => {
            el.classList.toggle('active', parseInt(el.dataset.id) === convId);
        });

        // Load conversation details
        const res = await fetchAPI(`/api/conversations/${convId}`);
        if (res.success && res.data) {
            const conv = res.data;
            this.currentChatTitle.textContent = conv.title;
            this.messagesList.innerHTML = '';

            if (conv.messages && conv.messages.length > 0) {
                this.welcomeScreen.classList.add('hidden');
                conv.messages.forEach(msg => this.appendMessageBubble(msg));
            } else {
                this.welcomeScreen.classList.remove('hidden');
            }
            this.scrollToBottom();
        }
    },

    startNewChat() {
        this.currentConvId = null;
        this.currentChatTitle.textContent = "New Conversation";
        this.messagesList.innerHTML = '';
        this.welcomeScreen.classList.remove('hidden');
        this.closeSidebar();
        document.querySelectorAll('.history-item').forEach(el => el.classList.remove('active'));
    },

    async handleSendMessage() {
        const text = this.userInput.value.trim();
        if (!text) return;

        console.log("Sending message:", text);

        // Reset input field
        this.userInput.value = '';
        this.adjustInputHeight();
        this.updateCharCounter();
        this.toggleSendButton();

        // Hide welcome screen
        this.welcomeScreen.classList.add('hidden');

        // Append user message bubble immediately
        const userMsg = { role: 'user', content: text, timestamp: new Date().toISOString() };
        this.appendMessageBubble(userMsg);
        this.scrollToBottom();

        // Show typing indicator
        this.showTypingIndicator();

        // API Call
        const res = await fetchAPI('/api/chat', {
            method: 'POST',
            body: JSON.stringify({
                message: text,
                conversation_id: this.currentConvId
            })
        });

        this.hideTypingIndicator();

        if (res.success && res.data) {
            const data = res.data;
            this.currentConvId = data.conversation_id;
            this.currentChatTitle.textContent = data.conversation_title;

            // Append AI response bubble
            this.appendMessageBubble(data.ai_response);
            this.scrollToBottom();

            // Refresh history list
            this.loadConversations();
        } else {
            const errorText = res.message || '⚠️ Unable to connect to the AI service. Please check your API configuration.';
            showToast(errorText, 'error', 6000);
            
            // Append explicit error bubble in chat stream
            const errorMsg = {
                role: 'assistant',
                content: `⚠️ **AI Service Error**\n\n${errorText}\n\n*Please ensure GEMINI_API_KEY or OPENAI_API_KEY is configured in your .env file.*`,
                timestamp: new Date().toISOString()
            };
            this.appendMessageBubble(errorMsg);
            this.scrollToBottom();
        }
    },

    appendMessageBubble(msg) {
        const row = document.createElement('div');
        row.className = `message-row ${msg.role}`;

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = msg.role === 'user' ? '<i class="fa-solid fa-user"></i>' : '<i class="fa-solid fa-robot"></i>';

        const wrapper = document.createElement('div');
        wrapper.className = 'message-content-wrapper';

        const name = document.createElement('span');
        name.className = 'message-sender-name';
        name.textContent = msg.role === 'user' ? 'You' : 'NexusAI';

        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';

        if (msg.role === 'user') {
            bubble.textContent = msg.content;
        } else {
            // Render Markdown for AI Assistant responses
            if (window.marked) {
                bubble.innerHTML = marked.parse(msg.content);
            } else {
                bubble.textContent = msg.content;
            }
            this.wrapCodeBlocks(bubble);
        }

        // Toolbar / timestamp
        const actions = document.createElement('div');
        actions.className = 'message-actions';

        const time = document.createElement('span');
        time.className = 'message-time';
        time.textContent = this.formatTime(msg.timestamp);
        actions.appendChild(time);

        if (msg.role === 'assistant') {
            // Copy message button
            const copyBtn = document.createElement('button');
            copyBtn.className = 'action-btn';
            copyBtn.innerHTML = '<i class="fa-regular fa-copy"></i> Copy';
            copyBtn.addEventListener('click', () => {
                navigator.clipboard.writeText(msg.content);
                showToast('Response copied to clipboard', 'success');
            });
            actions.appendChild(copyBtn);

            // Regenerate button
            const regenBtn = document.createElement('button');
            regenBtn.className = 'action-btn';
            regenBtn.innerHTML = '<i class="fa-solid fa-rotate-right"></i> Regenerate';
            regenBtn.addEventListener('click', () => this.regenerateResponse());
            actions.appendChild(regenBtn);
        }

        wrapper.appendChild(name);
        wrapper.appendChild(bubble);
        wrapper.appendChild(actions);

        row.appendChild(avatar);
        row.appendChild(wrapper);

        this.messagesList.appendChild(row);
    },

    wrapCodeBlocks(container) {
        container.querySelectorAll('pre code').forEach((codeBlock) => {
            const pre = codeBlock.parentNode;
            if (pre.parentNode.classList.contains('code-block-wrapper')) return;

            const wrapper = document.createElement('div');
            wrapper.className = 'code-block-wrapper';

            const header = document.createElement('div');
            header.className = 'code-block-header';
            
            const langClass = Array.from(codeBlock.classList).find(c => c.startsWith('language-'));
            const lang = langClass ? langClass.replace('language-', '') : 'code';
            
            header.innerHTML = `
                <span>${lang}</span>
                <button class="copy-code-btn"><i class="fa-regular fa-copy"></i> Copy code</button>
            `;

            header.querySelector('.copy-code-btn').addEventListener('click', () => {
                navigator.clipboard.writeText(codeBlock.innerText);
                showToast('Code copied to clipboard!', 'success');
            });

            pre.parentNode.insertBefore(wrapper, pre);
            wrapper.appendChild(header);
            wrapper.appendChild(pre);
        });
    },

    showTypingIndicator() {
        this.typingIndicator.classList.remove('hidden');
        this.scrollToBottom();
    },

    hideTypingIndicator() {
        this.typingIndicator.classList.add('hidden');
    },

    scrollToBottom() {
        setTimeout(() => {
            this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        }, 50);
    },

    async regenerateResponse() {
        if (!this.currentConvId) return;

        this.showTypingIndicator();
        const res = await fetchAPI('/api/chat/regenerate', {
            method: 'POST',
            body: JSON.stringify({ conversation_id: this.currentConvId })
        });
        this.hideTypingIndicator();

        if (res.success && res.data) {
            // Reload whole conversation messages
            this.selectConversation(this.currentConvId);
            showToast('Response regenerated successfully.', 'success');
        } else {
            showToast(res.message || 'Failed to regenerate response.', 'error');
        }
    },

    // Voice Input (Web Speech API)
    initVoiceInput() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            this.voiceBtn.style.display = 'none';
            return;
        }

        this.speechRecognition = new SpeechRecognition();
        this.speechRecognition.continuous = false;
        this.speechRecognition.interimResults = false;
        this.speechRecognition.lang = 'en-US';

        this.speechRecognition.onstart = () => {
            this.isRecording = true;
            this.voiceBtn.classList.add('recording');
            showToast('Listening... Speak now.', 'info', 3000);
        };

        this.speechRecognition.onend = () => {
            this.isRecording = false;
            this.voiceBtn.classList.remove('recording');
        };

        this.speechRecognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            this.userInput.value = (this.userInput.value + ' ' + transcript).trim();
            this.adjustInputHeight();
            this.updateCharCounter();
            this.toggleSendButton();
        };

        this.voiceBtn.addEventListener('click', () => {
            if (this.isRecording) {
                this.speechRecognition.stop();
            } else {
                this.speechRecognition.start();
            }
        });
    },

    // Search Conversations History
    async performSearch(query) {
        const res = await fetchAPI(`/api/conversations/search?q=${encodeURIComponent(query)}`);
        if (res.success && Array.isArray(res.data)) {
            this.renderHistoryItems(res.data);
        }
    },

    // Export Conversation
    exportChat() {
        if (!this.currentConvId) {
            showToast('No active conversation to export.', 'error');
            return;
        }
        window.location.href = `/api/conversations/${this.currentConvId}/export?format=md`;
    },

    // Rename Conversation Modal
    openRenameModal() {
        if (!this.currentConvId) {
            showToast('No active conversation selected.', 'error');
            return;
        }
        const input = document.getElementById('rename-input');
        input.value = this.currentChatTitle.textContent;
        document.getElementById('rename-modal').classList.remove('hidden');
    },

    async saveRename() {
        const newTitle = document.getElementById('rename-input').value.trim();
        if (!newTitle) return;

        const res = await fetchAPI(`/api/conversations/${this.currentConvId}`, {
            method: 'PUT',
            body: JSON.stringify({ title: newTitle })
        });

        if (res.success) {
            this.currentChatTitle.textContent = newTitle;
            document.getElementById('rename-modal').classList.add('hidden');
            this.loadConversations();
            showToast('Conversation renamed!', 'success');
        }
    },

    // Delete Conversation Modal
    openDeleteModal() {
        if (!this.currentConvId) return;
        document.getElementById('delete-modal').classList.remove('hidden');
    },

    async confirmDelete() {
        if (!this.currentConvId) return;

        const res = await fetchAPI(`/api/conversations/${this.currentConvId}`, {
            method: 'DELETE'
        });

        document.getElementById('delete-modal').classList.add('hidden');

        if (res.success) {
            showToast('Conversation deleted.', 'info');
            this.startNewChat();
            this.loadConversations();
        } else {
            showToast(res.message || 'Failed to delete conversation.', 'error');
        }
    },

    formatTime(isoString) {
        if (!isoString) return '';
        const d = new Date(isoString);
        return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
};
