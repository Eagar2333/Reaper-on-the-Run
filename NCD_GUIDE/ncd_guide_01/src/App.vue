<script setup>
// --- 导入Vue核心功能和第三方库 ---
import { ref, onMounted, onUnmounted, computed, watchEffect, nextTick } from 'vue'; 
import { marked } from 'marked'; 

// --- 配置 (Configuration) ---
const API_BASE_URL = '/api';

// --- 状态管理 (State) ---
const userId = ref(null);
const sessionLogId = ref(null);

// 【修改】默认先展示习题 ('exercises')
const activeTab = ref('exercises');

// 当前显示的视图
const currentView = ref('list');

// 【新增】用于记录列表页的滚动位置
const listScrollTop = ref(0);

// 索引列表
const materialsIndex = ref([]);
const exercisesIndex = ref([]);

// 当前内容
const currentItem = ref(null);

// 习题状态
const exerciseStates = ref({});

// --- 日志系统 ---
const logEvent = async (event, data) => {
  if (!sessionLogId.value) return;
  const logPayload = {
    sessionLogId: sessionLogId.value,
    userId: userId.value,
    timestamp: Date.now(),
    event: event,
    data: data || {}, 
  };
  try {
    fetch(`${API_BASE_URL}/log02`, { 
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(logPayload),
    }).catch(e => console.error(e));
  } catch (e) { console.error(e); }
};

// --- 计算属性 ---
const currentMaterialHtml = computed(() => {
  if (currentItem.value && currentItem.value.markdownContent) {
    return marked(currentItem.value.markdownContent);
  }
  return '';
});

const userAnswers = computed({
  get: () => {
    if (!currentItem.value) return {};
    const state = exerciseStates.value[currentItem.value.id];
    return state ? state.answers : {};
  },
  set: (newAnswers) => {
    if (!currentItem.value) return;
    if (!exerciseStates.value[currentItem.value.id]) {
      exerciseStates.value[currentItem.value.id] = { answers: {}, submitted: false, result: null };
    }
    exerciseStates.value[currentItem.value.id].answers = newAnswers;
  }
});

const isSubmitted = computed(() => {
  if (!currentItem.value) return false;
  const state = exerciseStates.value[currentItem.value.id];
  return state ? state.submitted : false;
});

const exerciseResult = computed(() => {
  if (!isSubmitted.value || !currentItem.value || !currentItem.value.questions) return null;
  const state = exerciseStates.value[currentItem.value.id];
  if (state && state.result) return state.result;

  let correctCount = 0;
  const totalQuestions = currentItem.value.questions.length;
  const currentAnswers = userAnswers.value;

  currentItem.value.questions.forEach(q => {
    if (currentAnswers[q.id] === q.correct_answer) {
      correctCount++;
    }
  });

  const correctRate = totalQuestions > 0 ? correctCount / totalQuestions : 0;
  const passed = correctRate >= 0.7;
  const result = { correctCount, totalQuestions, passed };
  
  if (exerciseStates.value[currentItem.value.id]) {
      exerciseStates.value[currentItem.value.id].result = result;
  }
  return result;
});

// --- 事件处理 ---
function handleBrowserBack(event) {
  if (currentView.value === 'detail') {
    goBack();
  }
}

function handleBeforeUnload(event) {
  event.returnValue = '您确定要离开吗？';
  return event.returnValue;
}

// --- 方法 ---
function selectTab(tabName) {
  if (activeTab.value === tabName && currentView.value === 'detail') {
     goBack();
     return;
  }
  // 切换标签时重置滚动
  listScrollTop.value = 0;
  window.scrollTo(0, 0);

  activeTab.value = tabName;
  currentView.value = 'list';
  currentItem.value = null;
}

async function fetchIndexes() {
  try {
    const materialsRes = await fetch(`${API_BASE_URL}/materials/index`);
    materialsIndex.value = await materialsRes.json();
    const exercisesRes = await fetch(`${API_BASE_URL}/exercises/index`);
    exercisesIndex.value = await exercisesRes.json();
  } catch (error) {
    console.error("获取索引失败:", error);
    alert("无法加载数据");
  }
}

function navigateToDetail() {
  // 记录位置
  listScrollTop.value = window.scrollY;
  currentView.value = 'detail';
  history.pushState({ view: 'detail' }, '');
  // 强制置顶
  window.scrollTo(0, 0);
}

async function viewMaterial(item) {
  try {
    const response = await fetch(`${API_BASE_URL}/materials/${item.id}`);
    const markdownText = await response.text();
    currentItem.value = { ...item, markdownContent: markdownText };
    // 【修改】去掉了 startProgressTimer
    navigateToDetail(); 
  } catch (error) { console.error(error); }
}

async function startExercise(item) {
  try {
    const response = await fetch(`${API_BASE_URL}/exercises/${item.id}`);
    const exerciseData = await response.json();
    currentItem.value = exerciseData;
    if (!exerciseStates.value[item.id]) {
      exerciseStates.value[item.id] = { answers: {}, submitted: false, result: null };
    }
    navigateToDetail(); 
  } catch (error) { console.error(error); }
}

function submitAnswers() {
  const allAnswered = currentItem.value.questions.every(q => userAnswers.value[q.id]);
  if (!allAnswered) {
    alert("请回答所有问题后再提交！");
    return;
  }
  if (exerciseStates.value[currentItem.value.id]) {
    exerciseStates.value[currentItem.value.id].submitted = true;
    const result = exerciseResult.value;
    logEvent('submit_answers', {
      exerciseId: currentItem.value.id,
      exerciseTitle: currentItem.value.title,
      answers: userAnswers.value,
      correctCount: result.correctCount,
      totalQuestions: result.totalQuestions,
      passed: result.passed,
    });
  }
}

function resetExercise() {
  if (currentItem.value && exerciseStates.value[currentItem.value.id]) {
    logEvent('reset_exercise', {
      exerciseId: currentItem.value.id,
      exerciseTitle: currentItem.value.title,
    });
    exerciseStates.value[currentItem.value.id] = { answers: {}, submitted: false, result: null };
  }
}

function goBack() {
  currentView.value = 'list';
  currentItem.value = null;
  // 【新增】恢复位置
  nextTick(() => {
    window.scrollTo(0, listScrollTop.value);
  });
}

// 【修改】资料状态简化
function getMaterialStatus(materialId) {
  return {
    text: '阅读', 
    class: '', // 原样式中无特定颜色需求，或保持默认
  };
}

function getExerciseStatus(exerciseId) {
  const state = exerciseStates.value[exerciseId];
  if (!state || !state.submitted) {
    return { text: '未作答', class: 'status-unanswered' };
  }
  if (state.result && state.result.passed) {
    return { text: '合格', class: 'status-passed' };
  } else {
    return { text: '不合格', class: 'status-failed' };
  }
}

function checkCompletionStatus() {
  // 1. 检查是否所有练习都达到了“合格”状态
  const allExercisesPassed = exercisesIndex.value.every(exercise => {
    return getExerciseStatus(exercise.id).text === '合格';
  });
  // 2. 记录检查结果
  logEvent('check_completion', { allExercisesPassed });
  // 3. 无论用户是否全部合格，统一弹出感谢提示
  alert("感谢参与本次学习！\n如果确定结束学习，可以关闭此页面。");
}

onMounted(() => {
  const userIdRegex = /^[a-zA-Z0-9]+$/; 
  let promptedUserId = '';
  while (true) {
    promptedUserId = prompt("请设置一个用户ID开始学习：\n(只允许使用字母和数字)");
    if (promptedUserId === null) {
      promptedUserId = 'user_cancelled_' + Date.now();
      break;
    }
    promptedUserId = promptedUserId.trim();
    if (userIdRegex.test(promptedUserId)) break; 
    else if (promptedUserId !== '') alert("输入无效。");
  }
  userId.value = promptedUserId;
  sessionLogId.value = `${userId.value}_${Date.now()}`;
  logEvent('session_start', { userAgent: navigator.userAgent });

  fetchIndexes();
  window.addEventListener('popstate', handleBrowserBack);
  window.addEventListener('beforeunload', handleBeforeUnload);
});

onUnmounted(() => {
  window.removeEventListener('popstate', handleBrowserBack);
  window.removeEventListener('beforeunload', handleBeforeUnload);
});

watchEffect(() => {
  if (!sessionLogId.value) return;
  logEvent('view_change', {
    tab: activeTab.value,
    view: currentView.value,
    itemId: currentItem.value?.id || null,
  });
  // 注意：不再此处强制 scrollTo(0,0)，已移至方法内部
});
</script>

<template>
  <div id="app-container">
    <header class="header">
      <button v-if="currentView === 'detail'" @click="goBack" class="header-back-btn">&lt;</button>
      <h1>NCD知识指南</h1>
    </header>

    <div class="content">
      <!-- 案例习题模块 (现在作为默认Tab1) -->
      <div v-if="activeTab === 'exercises'">
        <div v-if="currentView === 'list'">
          <h2>案例习题列表</h2>
          <!-- 【还原】使用原始的 list-item 结构 -->
          <article v-for="item in exercisesIndex" :key="item.id" @click="startExercise(item)" class="list-item" :class="getExerciseStatus(item.id).class">
            <span class="item-title">{{ item.title }}</span>
            <span class="status-tag">{{ getExerciseStatus(item.id).text }}</span>
          </article>
          <button @click="checkCompletionStatus" class="completion-btn">完成学习</button>
        </div>
        <div v-if="currentView === 'detail' && currentItem">
          <article>
            <header><h4>{{ currentItem.title }}</h4></header>
            <p class="pre-wrap-text"><strong>案例背景：</strong>{{ currentItem.background }}</p>
            <div v-for="(question, index) in currentItem.questions" :key="question.id" class="question-block">
              <p><strong>{{ index + 1 }}. {{ question.text }}</strong></p>
              <fieldset>
                <label v-for="option in question.options" :key="option">
                  <input type="radio" :name="question.id" :value="option.charAt(0)" :checked="userAnswers[question.id] === option.charAt(0)" @change="userAnswers = {...userAnswers, [question.id]: option.charAt(0) }" :disabled="isSubmitted">
                  {{ option }}
                </label>
              </fieldset>
              <div v-if="isSubmitted" class="explanation" :class="{'correct': userAnswers[question.id] === question.correct_answer, 'incorrect': userAnswers[question.id] !== question.correct_answer}">
                <p>正确答案: {{ question.correct_answer }}. 你的选择: {{ userAnswers[question.id] || '未选择' }}.</p>
                <p><strong>解析:</strong> {{ question.explanation }}</p>
              </div>
            </div>
            <div v-if="!isSubmitted"><button @click="submitAnswers">提交答案</button></div>
            <div v-if="isSubmitted && exerciseResult" class="result-block">
              <h5 :class="exerciseResult.passed ? 'correct-text' : 'incorrect-text'">{{ exerciseResult.passed ? '🎉 合格' : '🤔 不合格' }}</h5>
              <p>你答对了 {{ exerciseResult.correctCount }} / {{ exerciseResult.totalQuestions }} 题。</p>
              <button v-if="exerciseResult.correctCount < exerciseResult.totalQuestions" @click="resetExercise" class="secondary">重新作答</button>
            </div>
          </article>
        </div>
      </div>

      <!-- 学习资料模块 (现在作为Tab2) -->
      <div v-if="activeTab === 'materials'">
        <div v-if="currentView === 'list'">
          <h2>学习资料目录</h2>
          <!-- 【还原】使用原始的 list-item 结构 -->
          <article v-for="item in materialsIndex" :key="item.id" @click="viewMaterial(item)" class="list-item" :class="getMaterialStatus(item.id).class">
            <span class="item-title">{{ item.title }}</span>
            <span class="status-tag">{{ getMaterialStatus(item.id).text }}</span>
          </article>
        </div>
        <div v-if="currentView === 'detail' && currentItem">
          <div class="markdown-body" v-html="currentMaterialHtml"></div>
        </div>
      </div>
    </div>

    <!-- 底部导航 (顺序已互换) -->
    <nav class="footer">
      <button @click="selectTab('exercises')" :class="{ 'active-tab': activeTab === 'exercises' }">✏️ 案例习题</button>
      <button @click="selectTab('materials')" :class="{ 'active-tab': activeTab === 'materials' }">📚 学习资料</button>
    </nav>
  </div>
</template>

<style>
/* --- 【完全恢复】您的原始CSS --- */

/* --- 全局和基础布局 --- */
html {
  -webkit-text-size-adjust: 100%;
}
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background-color: #f4f5f7;
  color: #212529;
}
#app-container {
  width: 100%;
  margin: 0 auto;
  background-color: white;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.content {
  flex-grow: 1;
  padding: 1.5rem;
  overflow-y: auto;
  padding-bottom: 80px;
}

/* --- 顶部导航栏 --- */
.header {
  display: flex;
  align-items: center;
  justify-content: center;
  position: sticky;
  top: 0;
  z-index: 10;
  padding: 0.75rem 50px;
  background-color: #1095c1;
  flex-shrink: 0;
}
.header h1 {
  margin: 0;
  font-size: 1.25rem;
  color: white;
}
.header-back-btn {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: none;
  color: white;
  font-size: 1.8rem;
  font-weight: bold;
  cursor: pointer;
  padding: 0;
}

/* --- 底部导航栏 --- */
.footer {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 0.5rem 0;
  border-top: 1px solid #e1e4e8;
  background-color: white;
  flex-shrink: 0;
  position: sticky;
  bottom: 0;
  z-index: 10;
  width: 100%;
}
.footer button {
  background-color: transparent;
  border: none;
  color: #546e7a;
  padding: 0.5rem 0;
  font-weight: 500;
  cursor: pointer;
  transition: color 0.2s ease;
}
.footer button.active-tab {
  color: #1095c1;
}

/* --- 内容区域样式 --- */
.list-item {
  padding: 1rem;
  margin-bottom: 0.5rem; /* <--- 已从 0.75rem 缩小，用于调整列表项间距 */
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
  border: 1px solid #e0e0e0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.list-item:hover {
  border-color: #1095c1;
  background-color: #f6f8fa;
}
.list-item .item-title {
  flex-grow: 1;
}
.status-tag {
  font-size: 0.8em;
  color: #757575;
  font-weight: bold;
}
.status-passed {
  background-color: #f1f8e9;
}
.status-passed .status-tag {
  color: #558b2f;
}
.status-failed {
  background-color: #fff0f1;
}
.status-failed .status-tag {
  color: #c62828;
}
.markdown-body h1,
.markdown-body h2 {
  border-bottom: 1px solid #e1e4e8;
  padding-bottom: 0.3em;
}

/* --- 习题和答案解析样式 --- */
/* 用于保留文本中的换行符 */
.pre-wrap-text {
  white-space: pre-wrap;
}
.question-block {
  margin-bottom: 1.5rem;
}
.explanation {
  padding: 0.75rem;
  margin-top: 0.75rem;
  border-radius: 4px;
  border-left: 4px solid;
}
.explanation.correct {
  border-color: #4caf50;
  background-color: #e8f5e9;
}
.explanation.incorrect {
  border-color: #f44336;
  background-color: #ffebee;
}
.explanation p {
  margin: 0 0 0.25rem 0;
}
.result-block {
  margin-top: 1.5rem;
  padding: 1rem;
  border: 1px solid #e1e4e8;
  border-radius: 4px;
  text-align: center;
}
.result-block .correct-text {
  color: #388e3c;
}
.result-block .incorrect-text {
  color: #d32f2f;
}

/* 【新增】完成学习按钮的样式 */
.completion-btn {
  display: block;
  width: 100%;
  padding: 1rem;
  margin-top: 3.5rem;
  background-color: #88b5dd;
  color: white;
  border: none;
  border-radius: 20px;
  font-size: 1.25rem;
  font-weight: bold;
  cursor: pointer;
  text-align: center;
  transition: background-color 0.2s ease;
}
.completion-btn:hover {
  background-color: #0d7a9e; /* 鼠标悬停时颜色变深 */
}
</style>