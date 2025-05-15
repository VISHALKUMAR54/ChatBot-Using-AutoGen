document.addEventListener('DOMContentLoaded', function() {
    // Chat functionality
    const chatContainer = document.getElementById('message-container');
    const messageForm = document.getElementById('message-form');
    const messageInput = document.getElementById('message-input');
    const newChatBtn = document.getElementById('new-chat-btn');
    const chatIdField = document.getElementById('chat-id');
    
    // Only initialize chat if we're on the chat page
    if (chatContainer && messageForm) {
        // Load initial messages
        loadMessages();
        
        // Handle message submission
        messageForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const message = messageInput.value.trim();
            if (!message) return;
            
            // Disable form while processing
            messageInput.disabled = true;
            document.getElementById('send-btn').disabled = true;
            
            // Get chat ID
            const chatId = chatIdField.value;
            
            // Send message to server
            fetch(`/api/chats/${chatId}/messages`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Clear input
                    messageInput.value = '';
                    
                    // Add messages to UI
                    data.messages.forEach(msg => {
                        addMessageToUI(msg);
                    });
                    
                    // Update chat title if needed
                    updateChatsList();
                } else {
                    showError(data.error || 'An error occurred while sending the message');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showError('An error occurred while sending the message');
            })
            .finally(() => {
                // Re-enable form
                messageInput.disabled = false;
                document.getElementById('send-btn').disabled = false;
                messageInput.focus();
            });
        });
        
        // Handle new chat button
        if (newChatBtn) {
            newChatBtn.addEventListener('click', function() {
                createNewChat();
            });
        }
    }
    
    // Function to load messages for the current chat
    function loadMessages() {
        const chatId = chatIdField.value;
        if (!chatId) return;
        
        // Show loading spinner
        chatContainer.innerHTML = '<div class="d-flex justify-content-center my-5"><div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div></div>';
        
        fetch(`/api/chats/${chatId}/messages`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Clear container
                    chatContainer.innerHTML = '';
                    
                    // Add messages to UI
                    if (data.messages.length === 0) {
                        chatContainer.innerHTML = `
                            <div class="text-center my-5 text-muted">
                                <div class="mb-3">
                                    <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" fill="currentColor" class="bi bi-chat-dots" viewBox="0 0 16 16">
                                        <path d="M5 8a1 1 0 1 1-2 0 1 1 0 0 1 2 0zm4 0a1 1 0 1 1-2 0 1 1 0 0 1 2 0zm3 1a1 1 0 1 0 0-2 1 1 0 0 0 0 2z"/>
                                        <path d="m2.165 15.803.02-.004c1.83-.363 2.948-.842 3.468-1.105A9.06 9.06 0 0 0 8 15c4.418 0 8-3.134 8-7s-3.582-7-8-7-8 3.134-8 7c0 1.76.743 3.37 1.97 4.6a10.437 10.437 0 0 1-.524 2.318l-.003.011a10.722 10.722 0 0 1-.244.637c-.079.186.074.394.273.362a21.673 21.673 0 0 0 .693-.125zm.8-3.108a1 1 0 0 0-.287-.801C1.618 10.83 1 9.468 1 8c0-3.192 3.004-6 7-6s7 2.808 7 6c0 3.193-3.004 6-7 6a8.06 8.06 0 0 1-2.088-.272 1 1 0 0 0-.711.074c-.387.196-1.24.57-2.634.893a10.97 10.97 0 0 0 .398-2z"/>
                                    </svg>
                                </div>
                                <h5>No messages yet</h5>
                                <p>Start a conversation by typing a message below.</p>
                            </div>
                        `;
                    } else {
                        data.messages.forEach(msg => {
                            addMessageToUI(msg);
                        });
                    }
                    
                    // Scroll to bottom
                    scrollToBottom();
                } else {
                    showError(data.error || 'An error occurred while loading messages');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showError('An error occurred while loading messages');
            });
    }
    
    // Function to add a message to the UI
    function addMessageToUI(message) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', 'd-flex', 'flex-column', message.sender);
        
        // Format the timestamp
        const timestamp = new Date(message.timestamp);
        const formattedTime = timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        // Add typing animation for bot messages that are new
        const isNewBotMessage = message.sender === 'bot' && !document.contains(messageDiv);
        
        if (isNewBotMessage) {
            // Create a typing indicator first
            const typingIndicator = document.createElement('div');
            typingIndicator.classList.add('typing-indicator', 'message', 'bot');
            typingIndicator.innerHTML = `
                <div class="d-flex align-items-center">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            `;
            chatContainer.appendChild(typingIndicator);
            scrollToBottom();
            
            // After a short delay, replace with the actual message
            setTimeout(() => {
                typingIndicator.remove();
                
                // Add sender name for better clarity
                const senderName = message.sender === 'bot' ? 'AutoGen Assistant' : 'You';
                
                messageDiv.innerHTML = `
                    <div class="message-header d-flex justify-content-between align-items-center mb-2">
                        <span class="message-sender small fw-bold">${senderName}</span>
                        <span class="message-time small text-muted">${formattedTime}</span>
                    </div>
                    <div class="message-content">${formatMessageContent(message.content)}</div>
                `;
                
                // Add animation class
                messageDiv.classList.add('message-animate');
                
                chatContainer.appendChild(messageDiv);
                scrollToBottom();
                
                // Add copy button for bot messages
                if (message.sender === 'bot') {
                    const copyBtn = document.createElement('button');
                    copyBtn.classList.add('copy-btn', 'btn', 'btn-sm', 'btn-outline-light', 'position-absolute');
                    copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
                    copyBtn.title = 'Copy to clipboard';
                    messageDiv.appendChild(copyBtn);
                    
                    copyBtn.addEventListener('click', function() {
                        const content = message.content;
                        navigator.clipboard.writeText(content).then(() => {
                            copyBtn.innerHTML = '<i class="fas fa-check"></i>';
                            setTimeout(() => {
                                copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
                            }, 2000);
                        });
                    });
                }
            }, 1000);
        } else {
            // Add sender name for better clarity
            const senderName = message.sender === 'bot' ? 'AutoGen Assistant' : 'You';
            
            messageDiv.innerHTML = `
                <div class="message-header d-flex justify-content-between align-items-center mb-2">
                    <span class="message-sender small fw-bold">${senderName}</span>
                    <span class="message-time small text-muted">${formattedTime}</span>
                </div>
                <div class="message-content">${formatMessageContent(message.content)}</div>
            `;
            
            chatContainer.appendChild(messageDiv);
            scrollToBottom();
            
            // Add copy button for bot messages
            if (message.sender === 'bot') {
                const copyBtn = document.createElement('button');
                copyBtn.classList.add('copy-btn', 'btn', 'btn-sm', 'btn-outline-light', 'position-absolute');
                copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
                copyBtn.title = 'Copy to clipboard';
                messageDiv.appendChild(copyBtn);
                
                copyBtn.addEventListener('click', function() {
                    const content = message.content;
                    navigator.clipboard.writeText(content).then(() => {
                        copyBtn.innerHTML = '<i class="fas fa-check"></i>';
                        setTimeout(() => {
                            copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
                        }, 2000);
                    });
                });
            }
        }
    }
    
    // Function to format message content with Markdown-like syntax
    function formatMessageContent(content) {
        // Replace code blocks
        content = content.replace(/```([\s\S]*?)```/g, '<pre class="bg-dark text-light p-2 rounded"><code>$1</code></pre>');
        
        // Replace inline code
        content = content.replace(/`([^`]+)`/g, '<code class="bg-dark text-light px-1 rounded">$1</code>');
        
        // Replace line breaks
        content = content.replace(/\n/g, '<br>');
        
        return content;
    }
    
    // Function to scroll to the bottom of the chat container
    function scrollToBottom() {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
    
    // Function to show an error message
    function showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.classList.add('alert', 'alert-danger', 'mt-3');
        errorDiv.textContent = message;
        
        const parentElement = chatContainer.parentElement;
        parentElement.insertBefore(errorDiv, chatContainer);
        
        // Remove error after 5 seconds
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }
    
    // Function to create a new chat
    function createNewChat() {
        fetch('/api/chats/new', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Redirect to the new chat
                window.location.href = `/chat?chat_id=${data.chat._id}`;
            } else {
                showError(data.error || 'An error occurred while creating a new chat');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showError('An error occurred while creating a new chat');
        });
    }
    
    // Function to update chats list in sidebar
    function updateChatsList() {
        const chatsList = document.getElementById('chats-list');
        if (!chatsList) return;
        
        fetch('/api/chats')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Update chats list
                    chatsList.innerHTML = '';
                    
                    data.chats.forEach(chat => {
                        const chatItem = document.createElement('div');
                        chatItem.classList.add('chat-item');
                        
                        // Add active class if current chat
                        if (chat._id === chatIdField.value) {
                            chatItem.classList.add('active');
                        }
                        
                        chatItem.innerHTML = `
                            <div class="d-flex justify-content-between align-items-center">
                                <div class="chat-title">${chat.title}</div>
                                <small class="text-muted">${formatDate(new Date(chat.created_at))}</small>
                            </div>
                        `;
                        
                        chatItem.addEventListener('click', function() {
                            window.location.href = `/chat?chat_id=${chat._id}`;
                        });
                        
                        chatsList.appendChild(chatItem);
                    });
                }
            })
            .catch(error => {
                console.error('Error updating chats list:', error);
            });
    }
    
    // Function to format date for chat list
    function formatDate(date) {
        const now = new Date();
        const diff = now - date;
        const days = Math.floor(diff / (1000 * 60 * 60 * 24));
        
        if (days === 0) {
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        } else if (days === 1) {
            return 'Yesterday';
        } else if (days < 7) {
            return date.toLocaleDateString([], { weekday: 'short' });
        } else {
            return date.toLocaleDateString([], { month: 'short', day: 'numeric' });
        }
    }
    
    // Initialize chat list in the sidebar if we're on the chat page
    if (document.getElementById('chats-list')) {
        updateChatsList();
    }
});
