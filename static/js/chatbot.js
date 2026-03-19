document.addEventListener('DOMContentLoaded', function() {
    const toggleBtn = document.getElementById('chatbot-toggle');
    const chatWindow = document.getElementById('chatbot-window');
    const closeBtn = document.getElementById('chatbot-close');
    const inputField = document.getElementById('chatbot-input');
    const sendBtn = document.getElementById('chatbot-send');
    const messagesContainer = document.getElementById('chatbot-messages');

    if (!toggleBtn || !chatWindow) return;

    // Toggle chatbot window
    toggleBtn.addEventListener('click', function() {
        chatWindow.classList.toggle('d-none');
        toggleBtn.classList.toggle('d-none');
        if (!chatWindow.classList.contains('d-none')) {
            inputField.focus();
        }
    });

    // Close chatbot
    closeBtn.addEventListener('click', function() {
        chatWindow.classList.add('d-none');
        toggleBtn.classList.remove('d-none');
    });

    // Send message
    function sendMessage() {
        const message = inputField.value.trim();
        if (!message) return;

        // Add user message
        addMessage(message, 'user');
        inputField.value = '';

        // Show typing indicator
        const typingDiv = document.createElement('div');
        typingDiv.className = 'chat-message bot-message typing-indicator';
        typingDiv.innerHTML = '<em>En train d\'écrire...</em>';
        messagesContainer.appendChild(typingDiv);
        scrollToBottom();

        // Send to API
        fetch('/chatbot/api/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        })
        .then(function(response) { return response.json(); })
        .then(function(data) {
            // Remove typing indicator
            const typing = messagesContainer.querySelector('.typing-indicator');
            if (typing) typing.remove();

            if (data.response) {
                addMessage(data.response, 'bot');
            } else if (data.error) {
                addMessage('Désolé, une erreur s\'est produite.', 'bot');
            }
        })
        .catch(function() {
            const typing = messagesContainer.querySelector('.typing-indicator');
            if (typing) typing.remove();
            addMessage('Désolé, je ne peux pas répondre pour le moment.', 'bot');
        });
    }

    function addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'chat-message ' + (sender === 'user' ? 'user-message' : 'bot-message');
        messageDiv.textContent = text;
        messagesContainer.appendChild(messageDiv);
        scrollToBottom();
    }

    function scrollToBottom() {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    sendBtn.addEventListener('click', sendMessage);
    inputField.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
});
