/**
 * Chat Interface JavaScript
 * Handles: AJAX message sending, auto-scroll, textarea auto-resize,
 * suggestion chips, and Web Speech API voice input.
 */

(function () {
    'use strict';

    // DOM Elements
    const chatMessages = document.getElementById('chat-messages');
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    const voiceBtn = document.getElementById('voice-btn');
    const typingIndicator = document.getElementById('typing-indicator');
    const chatWelcome = document.getElementById('chat-welcome');

    // Config from Django template
    const config = window.CHAT_CONFIG || {};
    let isSending = false;

    // ===================================================================
    // Textarea Auto-Resize
    // ===================================================================

    function autoResize() {
        chatInput.style.height = 'auto';
        chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px';
    }

    chatInput.addEventListener('input', function () {
        autoResize();
        sendBtn.disabled = !this.value.trim();
    });

    // ===================================================================
    // Send Message
    // ===================================================================

    function formatMarkdown(text) {
        if (!text) return '';
        if (window.marked) {
            return window.marked.parse(text);
        }
        return escapeHtml(text).replace(/\n/g, '<br>');
    }

    function sendMessage(question, isVoice) {
        question = (question || '').trim();
        if (!question || isSending) return;

        isSending = true;
        sendBtn.disabled = true;

        // Hide welcome screen
        if (chatWelcome) {
            chatWelcome.style.display = 'none';
        }

        // Add user message to chat
        appendMessage('user', question, isVoice);

        // Clear input
        chatInput.value = '';
        autoResize();

        // Show typing indicator
        showTyping();

        // Send via AJAX
        fetch(config.sendUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': config.csrfToken,
            },
            body: JSON.stringify({
                question: question,
                session_id: config.sessionId,
                voice: !!isVoice,
            }),
        })
            .then(function (response) {
                if (!response.ok) {
                    return response.text().then(text => { throw new Error('Server error ' + response.status + ': ' + text); });
                }
                return response.json();
            })
            .then(function (data) {
                hideTyping();

                if (data.status === 'ok') {
                    appendBotMessage(data.query);
                } else {
                    appendErrorMessage(data.message || 'Something went wrong.');
                }
            })
            .catch(function (error) {
                hideTyping();
                console.error('Chat error:', error);
                appendErrorMessage(
                    'Error: ' + error.message
                );
            })
            .finally(function () {
                isSending = false;
                sendBtn.disabled = !chatInput.value.trim();
            });
    }

    // ===================================================================
    // Message Rendering
    // ===================================================================

    function appendMessage(type, text, isVoice) {
        var msgDiv = document.createElement('div');
        msgDiv.className = 'message message--' + type;

        var avatarText = type === 'user'
            ? (document.querySelector('.nav-user-avatar') || {}).textContent || 'U'
            : '';

        var voiceBadge = isVoice
            ? '<span class="message-voice-badge" title="Voice input">🎤</span>'
            : '';

        var now = new Date();
        var timeStr = now.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });

        msgDiv.innerHTML =
            '<div class="message-avatar message-avatar--' + type + '">' + avatarText + '</div>' +
            '<div class="message-content">' +
            '  <div class="message-bubble message-bubble--' + type + '">' +
            '    <p>' + escapeHtml(text) + '</p>' +
            '  </div>' +
            '  <div class="message-meta">' +
            voiceBadge +
            '    <time>' + timeStr + '</time>' +
            '  </div>' +
            '</div>';

        chatMessages.insertBefore(msgDiv, typingIndicator);
        scrollToBottom();
    }

    function appendBotMessage(query) {
        var msgDiv = document.createElement('div');
        msgDiv.className = 'message message--bot';

        var urgencyClass = 'urgency-tag--' + (query.urgency_level || 'low').toLowerCase();
        var specialtyTag = query.specialty
            ? '<span class="specialty-tag">' + escapeHtml(query.specialty) + '</span>'
            : '';

        var now = new Date();
        var timeStr = now.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });

        msgDiv.innerHTML =
            '<div class="message-avatar message-avatar--bot"></div>' +
            '<div class="message-content">' +
            '  <div class="message-bubble message-bubble--bot">' +
            '    <div class="message-pending-badge">' +
            '      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">' +
            '        <circle cx="12" cy="12" r="10"></circle>' +
            '        <polyline points="12 6 12 12 16 14"></polyline>' +
            '      </svg>' +
            '      Pending Verification' +
            '    </div>' +
            '    <div class="markdown-body">' + formatMarkdown(query.bot_response) + '</div>' +
            '  </div>' +
            '  <div class="message-meta">' +
            '    <span class="urgency-tag ' + urgencyClass + '">' +
            escapeHtml(query.urgency_display) + '</span>' +
            specialtyTag +
            '    <time>' + timeStr + '</time>' +
            '  </div>' +
            '</div>';

        chatMessages.insertBefore(msgDiv, typingIndicator);
        scrollToBottom();
    }

    function appendErrorMessage(text) {
        var msgDiv = document.createElement('div');
        msgDiv.className = 'message message--bot';

        msgDiv.innerHTML =
            '<div class="message-avatar message-avatar--bot"></div>' +
            '<div class="message-content">' +
            '  <div class="message-bubble message-bubble--bot" style="border-color: var(--color-danger-light);">' +
            '    <p style="color: var(--color-danger);">' + escapeHtml(text) + '</p>' +
            '  </div>' +
            '</div>';

        chatMessages.insertBefore(msgDiv, typingIndicator);
        scrollToBottom();
    }

    // ===================================================================
    // Typing Indicator
    // ===================================================================

    function showTyping() {
        if (typingIndicator) {
            typingIndicator.style.display = 'flex';
            scrollToBottom();
        }
    }

    function hideTyping() {
        if (typingIndicator) {
            typingIndicator.style.display = 'none';
        }
    }

    // ===================================================================
    // Scroll
    // ===================================================================

    function scrollToBottom() {
        requestAnimationFrame(function () {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        });
    }

    // Initial scroll
    scrollToBottom();

    // ===================================================================
    // Event Listeners
    // ===================================================================

    sendBtn.addEventListener('click', function () {
        sendMessage(chatInput.value, false);
    });

    chatInput.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(chatInput.value, false);
        }
    });

    // Suggestion chips
    document.querySelectorAll('.suggestion-chip').forEach(function (chip) {
        chip.addEventListener('click', function () {
            var question = this.getAttribute('data-question');
            if (question) {
                sendMessage(question, false);
            }
        });
    });

    // ===================================================================
    // Web Speech API — Voice Input
    // ===================================================================

    var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    var recognition = null;
    var isRecording = false;

    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = true;
        recognition.lang = 'en-US';
        recognition.maxAlternatives = 1;

        recognition.onstart = function () {
            isRecording = true;
            voiceBtn.classList.add('recording');
            voiceBtn.title = 'Listening... Click to stop';
            chatInput.placeholder = '🎤 Listening...';
        };

        recognition.onresult = function (event) {
            var transcript = '';
            for (var i = event.resultIndex; i < event.results.length; i++) {
                transcript += event.results[i][0].transcript;
            }
            chatInput.value = transcript;
            autoResize();
            sendBtn.disabled = !transcript.trim();

            // If final result, auto-send
            if (event.results[event.results.length - 1].isFinal) {
                // Small delay so user can see what was transcribed
                setTimeout(function () {
                    if (chatInput.value.trim()) {
                        sendMessage(chatInput.value, true);
                    }
                }, 500);
            }
        };

        recognition.onerror = function (event) {
            console.error('Speech recognition error:', event.error);
            stopRecording();
            if (event.error === 'not-allowed') {
                chatInput.placeholder = 'Microphone access denied. Please allow in browser settings.';
            } else {
                chatInput.placeholder = 'Voice input error. Please try again or type instead.';
            }
            setTimeout(function () {
                chatInput.placeholder = 'Type your health question here...';
            }, 3000);
        };

        recognition.onend = function () {
            stopRecording();
        };
    } else {
        // Browser doesn't support speech recognition
        if (voiceBtn) {
            voiceBtn.title = 'Voice input not supported in this browser';
            voiceBtn.style.opacity = '0.3';
            voiceBtn.style.cursor = 'not-allowed';
        }
    }

    function stopRecording() {
        isRecording = false;
        if (voiceBtn) {
            voiceBtn.classList.remove('recording');
            voiceBtn.title = 'Voice input (click to speak)';
        }
        chatInput.placeholder = 'Type your health question here...';
    }

    if (voiceBtn && recognition) {
        voiceBtn.addEventListener('click', function () {
            if (isRecording) {
                recognition.stop();
            } else {
                try {
                    recognition.start();
                } catch (e) {
                    // Already started
                    recognition.stop();
                }
            }
        });
    }

    // ===================================================================
    // Utility
    // ===================================================================

    function escapeHtml(str) {
        if (!str) return '';
        var div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    // Format existing messages on page load
    document.addEventListener('DOMContentLoaded', function() {
        document.querySelectorAll('.bot-message-text').forEach(function (el) {
            el.innerHTML = formatMarkdown(el.textContent);
        });
    });

})();
