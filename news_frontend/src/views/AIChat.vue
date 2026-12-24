<template>
  <div class="ai-chat-container">
    <van-nav-bar title="AI问答" fixed />
    
    <div class="chat-content">
      <div class="messages-container" ref="messagesContainer">
        <div 
          v-for="(message, index) in messages" 
          :key="index" 
          :class="['message', message.role === 'user' ? 'user-message' : 'ai-message']"
        >
          <div class="message-content">
            <div v-if="message.role === 'assistant' && message.content === ''" class="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <div v-else v-html="formatMessage(message.content)"></div>
            <div v-if="message.sources?.length" class="sources">
              <strong>参考新闻</strong>
              <router-link
                v-for="(source, sourceIndex) in message.sources"
                :key="source.newsId"
                :to="{ name: 'NewsDetail', params: { id: source.newsId } }"
              >
                [{{ sourceIndex + 1 }}] {{ source.title }}
              </router-link>
            </div>
          </div>
        </div>
      </div>
      
      <div class="input-container">
        <van-field
          v-model="userInput"
          rows="1"
          :maxlength="500"
          autosize
          type="textarea"
          placeholder="请输入问题..."
          class="chat-input"
          @keypress.enter.prevent="sendMessage"
        />
        <van-button 
          type="primary" 
          class="send-button" 
          :disabled="isLoading || !userInput.trim()" 
          @click="sendMessage"
        >
          发送
        </van-button>
      </div>
    </div>
    
    <tab-bar />
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import { showToast } from 'vant';
import * as marked from 'marked';
import DOMPurify from 'dompurify';
import TabBar from '../components/TabBar.vue';
import { apiConfig } from '../config/api';
import { useUserStore } from '../store/user';

const router = useRouter();
const userStore = useUserStore();
const messages = ref([
  { role: 'assistant', content: '你好！我是AI助手，有什么可以帮助你的吗？' }
]);
const userInput = ref('');
const messagesContainer = ref(null);
const isLoading = ref(false);

const formatMessage = (content) => DOMPurify.sanitize(marked.parse(content));

const scrollToBottom = async () => {
  await nextTick();
  const container = messagesContainer.value;
  if (container) container.scrollTop = container.scrollHeight;
};

const sendMessage = async () => {
  const question = userInput.value.trim();
  if (!question || isLoading.value) return;

  const token = userStore.token;
  if (!userStore.getLoginStatus || !token) {
    showToast('请先登录后再提问');
    router.push('/login');
    return;
  }

  isLoading.value = true;
  userInput.value = '';
  messages.value.push(
    { role: 'user', content: question },
    { role: 'assistant', content: '' }
  );
  const reply = messages.value.at(-1);
  scrollToBottom();

  try {
    const { data } = await axios.post(
      `${apiConfig.baseURL}/api/rag/AIchat`,
      { question },
      { headers: { Authorization: `Bearer ${token}` } }
    );

    if (data?.code !== 200 || typeof data.data?.answer !== 'string' || !data.data.answer.trim()) {
      reply.content = (data?.code !== 200 && data?.message) || '暂时没有收到回答，请稍后重试。';
      return;
    }

    reply.content = data.data.answer;
    reply.sources = data.data.sources;
  } catch (error) {
    const { status, data } = error.response || {};
    if (status === 401) {
      reply.content = '登录已过期，请重新登录。';
      if (userStore.token === token) {
        userStore.logout();
        showToast(reply.content);
        router.push('/login');
      }
    } else if (status === 422) {
      reply.content = '请输入 1 到 500 个字符的问题。';
    } else {
      reply.content = data?.message || '问答服务暂时不可用，请稍后重试。';
    }
  } finally {
    isLoading.value = false;
    scrollToBottom();
  }
};
</script>

<style scoped>
.ai-chat-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding-top: 46px;
  padding-bottom: 50px;
  box-sizing: border-box;
}

.chat-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 10px;
}

.message {
  margin-bottom: 10px;
  max-width: 80%;
}

.user-message {
  margin-left: auto;
}

.ai-message {
  margin-right: auto;
}

.message-content {
  padding: 10px;
  border-radius: 10px;
  word-break: break-word;
}

.user-message .message-content {
  background-color: #007aff;
  color: white;
}

.ai-message .message-content {
  background-color: #f2f2f2;
  color: #333;
}

.sources {
  display: grid;
  gap: 6px;
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid #ddd;
  font-size: 14px;
}

.input-container {
  display: flex;
  padding: 10px;
  border-top: 1px solid #eee;
  background-color: #fff;
}

.chat-input {
  flex: 1;
  margin-right: 10px;
}

.send-button {
  align-self: flex-end;
}

/* Markdown 样式 */
.message-content pre {
  background-color: #f8f8f8;
  padding: 10px;
  border-radius: 5px;
  overflow-x: auto;
}

.message-content code {
  background-color: rgba(0, 0, 0, 0.05);
  padding: 2px 4px;
  border-radius: 3px;
}

.message-content img {
  max-width: 100%;
}

/* 打字指示器 */
.typing-indicator {
  display: flex;
  padding: 5px;
}

.typing-indicator span {
  height: 8px;
  width: 8px;
  background-color: #999;
  border-radius: 50%;
  margin: 0 2px;
  display: inline-block;
  animation: bounce 1.5s infinite ease-in-out;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes bounce {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-5px);
  }
}

/* Markdown样式 */
:deep(pre) {
  background-color: #f0f0f0;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}

:deep(code) {
  font-family: monospace;
  background-color: #f0f0f0;
  padding: 2px 4px;
  border-radius: 4px;
}

:deep(p) {
  margin: 8px 0;
}

:deep(ul), :deep(ol) {
  padding-left: 20px;
}

:deep(a) {
  color: #1989fa;
  text-decoration: none;
}
</style>