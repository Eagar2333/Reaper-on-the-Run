<!--
  App.vue
  This is the main single-file component for the "Reaper On The Run" prototype.
  It contains all the necessary template, logic, and styling for the entire application,
  following the user's request for a simple, non-complex file structure for easy iteration.
  每个level包含一个由agent扮演的NPC角色，玩家与之对话以完成任务。
  Use 'npm run dev' to start the development server.
-->
<template>
<!-- =============================================================== -->
<!-- SVG Icon Definitions (Icon Library)                             -->
<!-- =============================================================== -->
  <svg width="0" height="0" style="position:absolute">
    <defs>
      <!-- Icon: Back Arrow (arrow-left) -->
      <symbol id="icon-arrow-left" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <line x1="19" y1="12" x2="5" y2="12"></line>
        <polyline points="12 19 5 12 12 5"></polyline>
      </symbol>
      
      <!-- Icon: Microphone (mic) -->
      <symbol id="icon-mic" viewBox="-0.2 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
        <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
        <line x1="12" y1="19" x2="12" y2="23"></line>
        <line x1="8" y1="23" x2="16" y2="23"></line>
      </symbol>
      
      <!-- Icon: Send -->
      <symbol id="icon-send" viewBox="0.5 -1 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <line x1="22" y1="2" x2="11" y2="13"></line>
        <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
      </symbol>
      
      <!-- Icon: Locked -->
      <symbol id="icon-locked" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
        <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
      </symbol>
      
      <!-- Icon: Unlocked (Ghost) -->
      <symbol id="icon-unlocked-ghost" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2">
        <path d="M10 9h.01M14 9h.01M12 3a7 7 0 0 1 7 7v1h1a2 2 0 1 1 0 4h-1v3l2 3H11a6 6 0 0 1-6-5.775v-.226H4a2 2 0 0 1 0-4h1v-1a7 7 0 0 1 7-7z"/>
        <path d="M11 14h2a1 1 0 0 0-2 0z"/>
      </symbol>
      
      <!-- Icon: Completed -->
      <symbol id="icon-completed" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="8" r="7"></circle>
        <polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline>
      </symbol>

      <!-- Icon: Help (Question Mark) -->
      <symbol id="icon-help" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10"></circle>
        <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path>
        <line x1="12" y1="17" x2="12.01" y2="17"></line>
      </symbol>

      <!-- Reincarnation Icon for Feedback Modal -->
      <symbol id="icon-reincarnation" viewBox="0 0 24 24">
        <path fill="currentColor" d="M12 23q-2.8 0-5.15-1.275T3 18.325V21H1v-6h6v2H4.525q1.2 1.8 3.163 2.9T12 21q1.875 0 3.513-.713t2.85-1.924q1.212-1.213 1.925-2.85T21 12h2q0 2.275-.863 4.275t-2.362 3.5q-1.5 1.5-3.5 2.363T12 23ZM1 12q0-2.275.863-4.275t2.362-3.5q1.5-1.5 3.5-2.362T12 1q2.8 0 5.15 1.275t3.85 3.4V3h2v6h-6V7h2.475q-1.2-1.8-3.163-2.9T12 3q-1.875 0-3.513.713t-2.85 1.924Q4.426 6.85 3.714 8.488T3 12H1Zm11 5l-1.55-3.45L7 12l3.45-1.575L12 7l1.575 3.425L17 12l-3.425 1.55L12 17Z"/>
      </symbol>
    </defs>
  </svg>
  <div id="app-container">
    <!-- =============================================================== -->
    <!-- BGM Player (Add this section)                                   -->
    <!-- =============================================================== -->
    <audio
      ref="bgmPlayer"
      :src="currentTrackSource"
      @ended="playNextTrack"
      preload="auto"
    >
      您的浏览器不支持音频播放。
    </audio>
    <!-- =============================================================== -->
    <!-- NEW: DYNAMIC BACKGROUND ELEMENT (Add this section)              -->
    <!-- =============================================================== -->
    <div class="dynamic-background">
      <div class="particles" id="particles-1"></div>
      <div class="particles" id="particles-2"></div>
      <div class="particles" id="particles-3"></div>
    </div>
    <!-- =============================================================== -->
    <!-- 1. STARTING PAGE                                                -->
    <!-- =============================================================== -->
    <div v-if="currentPage === 'start'" class="page start-page">
      <div class="start-page-title">
        <h1>死神很忙</h1>
        <h2>Reaper On The Run</h2>
      </div>
      <div class="start-page-picture"><img src="/ReaperOnTheRun.jpg" alt="Game Title Screen"></div>
      <button @click="startGame">开始游戏</button>
    </div>

    <!-- ================= NEW: STORY BACKGROUND PAGE ================== -->
    <div v-if="currentPage === 'storyPage'" class="page intro-page">
      <div class="intro-content">
        <h2>【死神公司入职须知】</h2>
        <h3>致：全体见习死神</h3>
        <p>欢迎加入死神公司，菜鸟！你可能听说过，这曾是宇宙间最稳定的铁饭碗。但，好日子到头了！<br><br>近年来，一股名为“非传染性疾病”（NCDs）的无形浪潮正席卷人间。这些本可预防的慢性顽疾，如今已成为全球死亡的主要原因，占所有死亡人数的 74%，让无数生命过早凋零。这不仅给无数家庭带去伤痛与经济重负，更让我们的灵魂接引工作量激增，加班成了家常便饭，连冥河都快交通堵塞了！<br><br>为此，管理层决定启动“来世健康干预”计划。而你，作为新人，你的晋升试炼就是：成功处理公司指派的五份“重点关注”灵魂档案。 你需要在他们轮回前，扮演“来世健康顾问”，指导他们活得更久一点，别再那么早回来给我们添乱！</p><p>这项任务是对健康知识与沟通技巧的巨大考验。但别怕，公司为你指派了一位经验丰富的死神导师，从科学饮食、运动、戒烟到沟通策略，随时能为你提供专业指导。</p><p>现在，穿上你的斗篷，拿起你的镰刀……去吧，菜鸟！为了我们不再加班的未来，也为了你自己的转正，奋斗吧！</p>
        <button @click="goToTutorial">下一步</button>
      </div>
    </div>
    <!-- =============================================================== -->

    <!-- ================= NEW: GAME TUTORIAL PAGE ===================== -->
    <div v-if="currentPage === 'tutorialPage'" class="page intro-page">
      <div class="intro-content">
        <h2>游戏教程</h2>
        <h3>核心目标: </h3>
        <p>通过你的对话引导，让每一个灵魂在下一世都能健康地活过 80岁。</p>
        <h3>1. 如何开始？</h3>
        <p>选择一个灵魂档案进入对话。在沟通中，随时点击TA名字旁的 “档案” 按钮，查阅其生平背景，这是找到问题关键的第一步。</p>
        <h3>2. 卡关了怎么办？</h3>
        <p>如果对话陷入僵局，或缺乏相关知识，请立即点击右上角的 “导师” 按钮。导师会为你提供专业的沟通策略和健康知识支持。</p>
        <p>
          注意：“导师”的建议由 AI 生成，仅供参考；如有实际健康问题，请咨询专业医生。
        </p>
        <h3>3. 怎样算过关？</h3>
        <p>当你认为引导成功时，点击 “送入轮回” 提交对话。系统会生成评估报告，只有来世寿命超过80岁才算挑战成功。</p>
        <h3>4. 失败了怎么办？</h3>
        <p>如果挑战失败，系统会让你选择：<br></br>【继续对话】：保留当前聊天记录，接着聊。<br></br>【重新挑战】：清空记录，从头再来。</p>
        <h3>最终目标：</h3>
        <p>成功引导所有灵魂后，前往 “个人主页” 提交你的转正申请，即可通关！</p>
        <h4>小贴士:语音输入是顺畅沟通的关键!</h4>
        <button @click="goToLevelSelect">我准备好了!</button>
      </div>
    </div>
    <!-- =============================================================== -->

    <!-- =============================================================== -->
    <!-- MAIN APPLICATION VIEW                                           -->
    <!-- This container holds all pages after the game has started.      -->
    <!-- =============================================================== -->
    <div v-else-if="currentPage !== 'start' && currentPage !== 'storyPage' && currentPage !== 'tutorialPage'" class="page main-app-view">
      
      <!-- 2. LEVEL CHOOSING MENU / LEVEL LIST -->
      <div v-if="currentPage === 'levelSelect'" class="content-view">
        <header class="app-header">
          <span>灵魂档案</span>
          <button class="mentor-button-round" @click="goToMentorChat">导师</button>
        </header>
        <main class="level-list">
          <div v-for="level in levels" :key="level.id" class="level-item" :class="{ locked: level.status === 'Locked', completed: level.status === 'Completed' }">
            <div class="level-main-area" @click="selectLevel(level)">
              <div class="level-avatar">
                <!-- 根据关卡状态显示不同图标 -->
                <svg v-if="level.status === 'Locked'" class="icon-svg">
                  <use href="#icon-locked"></use>
                </svg>
                <svg v-else-if="level.status === 'Completed'" class="icon-svg">
                  <use href="#icon-completed"></use>
                </svg>
                <svg v-else class="icon-svg">
                  <use href="#icon-unlocked-ghost"></use>
                </svg>
              </div>
              <div class="level-info">
                <div class="level-title">{{ level.title }}</div>
                <div class="level-difficulty">{{ level.difficulty }}</div>
              </div>
              <div class="level-status-area">
                <div class="level-status">{{ statusTranslations[level.status] || level.status }}</div>
                <button v-if="level.lastFeedback" class="feedback-button" @click.stop="showLevelFeedback(level)">轮回报告</button>
              </div>
            </div>
          </div>
        </main>
      </div>

      <!-- 3. SOUL NPC CHAT PAGE -->
      <div v-if="currentPage === 'npcChat' && currentNpc" class="content-view chat-view">
        <header class="app-header">
          <button class="back-button" @click="goBackToLevels"><svg class="icon-svg"><use href="#icon-arrow-left"></use></svg></button>
          <span class="header-title">
            {{ currentNpc.name }}
            <button class="info-button" @click="openLevelInfoModal">档案</button>
          </span>
          <button class="mentor-button-round" @click="goToMentorChat">导师</button>
        </header>
        <main class="chat-history">
          <div v-for="(message, index) in chatHistories[currentNpc.id]" :key="index" class="message-row" :class="message.sender">
            <!-- Avatars are clickable to show character profiles -->
            <div class="chat-avatar" :style="{ backgroundImage: `url(${message.sender === 'player' ? profilePicture : currentNpc.avatarUrl})` }"@click="showProfile(message.sender === 'player' ? 'player' : 'npc')"></div>
            <div class="message-bubble">{{ message.text }}</div>
          </div>
        </main>
        <footer class="chat-footer">
          <button 
            class="submit-button" 
            @click="submitForFeedback" 
            :disabled="isEvaluating"
            :class="{ locked: !isSubmitUnlocked }"
          >
            {{ submitButtonText }}
          </button>
          <textarea
            v-model="playerInput"
            :key="'textarea-npc'"
            placeholder="与彼岸对话..."
            @input="autoResize($event.target)"
            class="chat-textarea"
            :style="{ minHeight: '40px', maxHeight: '120px' }"
          ></textarea>
          <div class="chat-actions-right">
              <button 
                class="mic-button" 
                @click="toggleRecording(currentNpc.id)" 
                :class="{ 'recording': isRecording, 'preparing': isPreparing }"
                :disabled="isPreparing"
              >
                <!-- 如果正在准备中，显示省略号，否则显示麦克风图标 -->
                <span v-if="isPreparing" class="loading-dots">...</span>
                <svg v-else class="icon-svg"><use href="#icon-mic"></use></svg>
              </button>
              <button class="send-button" @click="sendMessage(currentNpc.id)" :disabled="isSendButtonDisabled"><svg class="icon-svg"><use href="#icon-send"></use></svg></button>
            </div>
        </footer>
      </div>

      <!-- 5. MENTOR CHAT PAGE -->
      <div v-if="currentPage === 'mentorChat'" class="content-view chat-view">
        <header class="app-header">
          <button class="back-button" @click="goBackFromMentor"><svg class="icon-svg"><use href="#icon-arrow-left"></use></svg></button>
          <span>死神导师</span>
          <div class="header-spacer"></div>
        </header>
        <main class="chat-history">
           <div v-for="(message, index) in chatHistories.Mentor" :key="index" class="message-row" :class="message.sender">
            <div class="chat-avatar"
                :style="{ backgroundImage: `url(${message.sender === 'player' ? profilePicture : mentorProfile.avatarUrl})` }"
                @click="showProfile(message.sender === 'player' ? 'player' : 'mentor')">
            </div>
            <div class="message-bubble" v-html="formatMessage(message.text)"></div>
          </div>
        </main>
        <footer class="chat-footer">
          <button class="reset-button" @click="resetMentorChat">重新<br>请教</button>
          <textarea
            v-model="playerInput"
            :key="'textarea-mentor'"
            placeholder="向导师请教…"
            @input="autoResize($event.target)"
            class="chat-textarea"
            :style="{ minHeight: '40px', maxHeight: '120px' }"
          ></textarea>
          <div class="chat-actions-right">
              <button 
                class="mic-button" 
                @click="toggleRecording('Mentor')"
                :class="{ 'recording': isRecording, 'preparing': isPreparing }"
                :disabled="isPreparing"
              >
                <!-- 如果正在准备中，显示省略号，否则显示麦克风图标 -->
                <span v-if="isPreparing" class="loading-dots">...</span>
                <svg v-else class="icon-svg"><use href="#icon-mic"></use></svg>
              </button>
              <button class="send-button" @click="sendMessage('Mentor')" :disabled="isSendButtonDisabled"><svg class="icon-svg"><use href="#icon-send"></use></svg></button>
            </div>
        </footer>
      </div>
      
      <!-- "ME" PAGE (Player Profile & Achievements) -->
      <div v-if="currentPage === 'mePage'" class="content-view">
        <header class="app-header">
          <span>死神执照</span>
          <button class="header-icon-button" @click="showHelp">
            <svg class="icon-svg"><use href="#icon-help"></use></svg>
          </button>
        </header>
        <main class="me-page-content">
          <!-- ================= NEW: PLAYER DASHBOARD ================= -->
          <div class="player-dashboard">
            <div class="dashboard-picture-container">
              <img 
                :src="profilePicture" 
                alt="Player Profile Picture" 
                class="dashboard-picture"
                @click="openImageViewer(profilePicture)"
              />
            </div>
            <div class="dashboard-info">
              <div class="info-item"><strong>员工代号:</strong> {{ userId }}</div>
              <div class="info-item"><strong>职级:</strong> {{ rankTitle }}</div>
              <div class="progress-section">
                <div class="info-item"><strong>考核进度:</strong> {{ completedLevelsCount }} / {{ levels.length }}</div>
                <div class="progress-bar-container">
                  <div class="progress-bar-fill" :style="{ width: assessmentProgress + '%' }"></div>
                </div>
              </div>
            </div>
          </div>
          <!-- ========================================================= -->
          
          <!-- ================= NEW: Memento Collection Shelf ================= -->
          <h3 class="shelf-title">我的珍藏</h3>
          <div class="memento-shelf">
            <div
              v-for="memento in mementos"
              :key="memento.id"
              class="memento-item"
              :class="{ locked: !unlockedMementos.has(memento.levelId) }"
              @click="unlockedMementos.has(memento.levelId) && showMementoDetail(memento)"
            >
              <img v-if="unlockedMementos.has(memento.levelId)" :src="memento.imageUrl" :alt="memento.name" class="memento-icon" />
              <span v-else class="locked-icon">?</span>
            </div>
          </div>
          <!-- =============================================================== -->

          <!-- ================= NEW: ASSESSMENT BUTTON ====================== -->
          <button class="assessment-button" @click="submitForAssessment">申请转正</button>
          <!-- =============================================================== -->

        </main>
      </div>

      <!-- GLOBAL BOTTOM NAVIGATION -->
      <nav v-if="['levelSelect', 'mePage'].includes(currentPage)" class="bottom-nav">
        <button :class="{ active: currentPage === 'levelSelect' }" @click="currentPage = 'levelSelect'">任务挑战</button>
        <button :class="{ active: currentPage === 'mePage' }" @click="currentPage = 'mePage'">个人主页</button>
      </nav>
    </div>

    <!-- =============================================================== -->
    <!-- MODALS (Pop-up windows)                                         -->
    <!-- =============================================================== -->

    <!-- USER ID INPUT MODAL (New) -->
    <div v-if="showUserIdModal" class="modal-overlay">
      <div class="user-id-modal">
        <h3>请设置一个玩家ID:</h3>
        <p class="modal-subtitle">(ID由英文或数字组成)</p>
        <input
          type="text"
          v-model="userIdInput"
          placeholder="e.g., Player123"
          @keyup.enter="confirmUserId"
        />
        <p class="error-text">{{ userIdError }}</p>
        <button @click="confirmUserId">确认</button>
      </div>
    </div>

    <!-- 4. SUBMIT FEEDBACK MODAL -->
    <div v-if="showFeedbackModal" class="modal-overlay">
      <div class="feedback-modal">
        <h3>轮回报告</h3>
        <div class="feedback-image"><svg class="feedback-svg-icon"><use href="#icon-reincarnation"></use></svg></div>
        <p><strong>灵魂姓名：</strong> {{ feedbackData.name }}</p>
        <p><strong>来世命数：</strong> {{ feedbackData.final_lifespan }}岁</p>
        <p><strong>生平剪影：</strong> {{ feedbackData.life_synopsis }}</p>
        <p><strong>关键反馈：</strong> {{ feedbackData.key_feedback }}</p>
        <p class="try-again-text">{{ feedbackData.message }}</p>
        <button @click="handleFeedbackClose">确认</button>
      </div>
    </div>

    <!-- LEVEL INFO MODAL -->
    <div v-if="showLevelInfoModal" class="modal-overlay">
      <div class="info-modal">
        <h3>灵魂档案</h3>
        <p><strong>姓名：</strong> {{ currentNpc.name }}</p>
        <p>{{ currentNpc.info }}</p>
        <button @click="closeLevelInfoModal">确认</button>
      </div>
    </div>

    <!-- CHARACTER PROFILE MODAL -->
    <div v-if="showProfileModal" class="modal-overlay">
      <div class="profile-modal">
        <h3>角色信息</h3>
        <div
          class="profile-avatar"
          :style="{ backgroundImage: `url(${profileData.avatar})` }"
          @click="openImageViewer(profileData.avatar)"
        ></div>
        <p><strong>身份:</strong> {{ profileData.name }}</p>
        <p><strong>简介:</strong> {{ profileData.info }}</p>
        <button @click="closeProfileModal">确认</button>
      </div>
    </div>

    <!-- LOADING MODAL -->
    <div v-if="isEvaluating" class="modal-overlay">
      <div class="loading-modal">
        <div class="loading-spinner"></div>
        <p>灵魂已入轮回，先知正在洞察来世命运...</p>
      </div>
    </div>

    <!-- ================= NEW: MEMENTO AWARD & DETAIL MODALS ================= -->
    <!-- This single modal component serves both for awarding and viewing details -->
    <div v-if="showMementoAwardModal || showMementoDetailModal" class="modal-overlay">
      <div class="memento-modal">
        <h3 class="memento-title">{{ showMementoAwardModal ? '恭喜！你获得了一枚' : '' }}</h3>
        <h3 class="memento-title-sub">- 灵魂印记 -</h3>
        <img 
          :src="currentMemento.imageUrl" 
          :alt="currentMemento.name" 
          class="memento-image-large"
          @click="openImageViewer(currentMemento.imageUrl)" 
        />
        <p class="memento-name">{{ currentMemento.name }}</p>
        <p class="memento-description">"{{ currentMemento.description }}"</p>
        <button @click="showMementoAwardModal ? handleMementoAwardClose() : closeMementoDetailModal()">确认</button>
      </div>
    </div>
    <!-- =================================================================== -->

    <!-- ================= NEW: FINAL ASSESSMENT MODAL ===================== -->
    <div v-if="showAssessmentModal" class="modal-overlay">
      <div class="memento-modal">
        <h3 class="memento-title">恭喜你，试炼完成！</h3>
        <h3 class="memento-title-sub">- 死神资格认证 -</h3>
        <img
          src="/Certificate.jpg"
          alt="Reaper Certificate"
          class="assessment-image"
          @click="openImageViewer('/Certificate.jpg')"
        />
        <p class="memento-name">你已成功引导所有迷途的灵魂。</p>
        <p class="memento-description">"你的耐心与智慧证明了你有资格成为一名真正的死神。欢迎加入我们的行列！"</p>
        <button @click="closeAssessmentModal">太棒了!</button>
      </div>
    </div>
    <!-- =================================================================== -->

    <!-- ================= NEW: IMAGE VIEWER MODAL ================= -->
    <!-- Displays a full-screen preview of an image, closes on click -->
    <div v-if="showImageViewerModal" class="modal-overlay image-viewer-overlay" @click="closeImageViewer">
      <img :src="imageViewerUrl" class="image-viewer-content" alt="Image Preview"/>
    </div>
    <!-- ========================================================= -->

  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, watch, nextTick, computed } from 'vue'; // Import onUnmounted and computed

// ===============================================================
// STATE MANAGEMENT
// All reactive data that drives the application's UI and logic.
// ===============================================================

// Controls which page/view is currently visible.
// Possible values: 'start', 'storyPage', 'tutorialPage', 'levelSelect', 'npcChat', 'mentorChat', 'mePage'
const currentPage = ref('start');

// Stores the page the user came from, essential for the 'back' button from the Mentor chat.
const previousPage = ref('');

// Holds the currently selected NPC/level object when in the npcChat view.
const currentNpc = ref(null);

// Bound to the text input field in chat footers.
const playerInput = ref('');
// --- 新增：语音识别状态 ---
const isRecording = ref(false); // 是否正在录音
const mediaRecorder = ref(null); // MediaRecorder 实例
const audioChunks = ref([]);     // 存储录音片段
const isPreparing = ref(false); // 新增：标记麦克风正在初始化
const wasBgmPlaying = ref(false); // 新增：标记录音前BGM是否在播放

// --- 控制发送按钮状态 ---
const isSendButtonDisabled = ref(false); // 控制发送按钮是否禁用

// --- User ID & Thread ID State ---
const userId = ref(''); // Stores the confirmed user ID for future use.
const sessionLogId = ref(''); // (New) Unique ID for the entire game session log file.
const userIdInput = ref(''); // Bound to the input field in the user ID modal.
const userIdError = ref(''); // For displaying validation errors in the modal.
const currentThreadId = ref(null); // (New) Holds the unique ID for the current conversation thread.

// --- Modal States ---
const showUserIdModal = ref(false);
const showFeedbackModal = ref(false);
const showLevelInfoModal = ref(false);
const showProfileModal = ref(false);
const showMementoAwardModal = ref(false); // NEW: For showing memento award pop-up
const showMementoDetailModal = ref(false); // NEW: For showing memento details from 'Me' page
const showImageViewerModal = ref(false); // NEW: For the full-screen image viewer
const showAssessmentModal = ref(false); // NEW: For the final assessment result

// --- Evaluation State ---
const isEvaluating = ref(false); // For showing loading state during evaluation

// --- Player Profile State (NEW) ---
const playerRank = ref('Apprentice'); // Possible values: 'Apprentice', 'Official'

// --- Data for Modals ---
// Holds the data for the feedback modal after a submission.
const feedbackData = reactive({ success: false, name: '', final_lifespan: 0, life_synopsis: '', key_feedback: '', message: '' });
// Holds the data for the character profile modal.
const profileData = reactive({ name: '', info: '', avatar: '' });
// NEW: Holds the data for the currently displayed memento (for both award and detail modals)
const currentMemento = ref(null);
// NEW: Holds the URL for the image viewer modal
const imageViewerUrl = ref('');


// --- Game Data ---
// Tracks which levels have been visited to control the auto-popup of the info modal.
const visitedLevels = reactive({});
// Mentor 专用的 thread_id，只有在用户主动 reset 时才会改变
const mentorThreadId = ref(null);

// Main data source for all levels.
// 'finalFeedback' stores the successful result to be shown if the level is re-visited.
const levels = reactive([
  { id: 'Agent1', name: '老张', title: '炉火燃尽春未至', difficulty: '挑战度：★☆☆☆☆', status: 'Unlocked', lastFeedback: null, info: '', avatarUrl: '/npc1.jpg' },
  { id: 'Agent2', name: '小胖', title: '死于安乐', difficulty: '挑战度：★★☆☆☆', status: 'Locked', lastFeedback: null, info: '', avatarUrl: '/npc2.jpg' },
  { id: 'Agent3', name: '李工', title: '[生命.exe]已停止响应', difficulty: '挑战度：★★★☆☆', status: 'Locked', lastFeedback: null, info: '', avatarUrl: '/npc3.jpg' },
  { id: 'Agent4', name: '王总', title: '举杯敬前程，落杯断余生', difficulty: '挑战度：★★★★☆', status: 'Locked', lastFeedback: null, info: '', avatarUrl: '/npc4.jpg' },
  { id: 'Agent5', name: '钱董', title: '补不回的童年', difficulty: '挑战度：★★★★★', status: 'Locked', lastFeedback: null, info: '', avatarUrl: '/npc5.jpg' },
]);

// (新增) 状态文本的中文映射
const statusTranslations = {
  Unlocked: '可挑战',
  Locked: '未解锁',
  Completed: '已完成'
};

// ================= NEW: Memento Data =================
// Hardcoded memento data for simplicity. Image paths are placeholders.
const mementos = reactive([
  { id: 1, levelId: 'Agent1', name: '炉中春芽', description: '那曾吞噬肺腑的烟尘，如今化作滋养新生的土壤，迎来迟到的春暖。', imageUrl: 'memento1.jpg' },
  { id: 2, levelId: 'Agent2', name: '已过期的健身卡', description: '这张卡片曾被遗忘在抽屉的角落。在你的鼓励下，它不再是遗憾的象征，而是一段健康旅程开始的纪念。', imageUrl: 'memento2.jpg' },
  { id: 3, levelId: 'Agent3', name: '未执行的代码', description: '一行被注释掉、从未执行的代码。下一次，将被提到最高优先级。', imageUrl: 'memento3.jpg' },
  { id: 4, levelId: 'Agent4', name: '盛满清茶的酒杯', description: '有一天，他换下烈酒，倒进了清茶。那是他第一次，为自己举杯。', imageUrl: 'memento4.jpg' },
  { id: 5, levelId: 'Agent5', name: '一个亿', description: '钱董将毕生积累的财富托付于你，嘱咐你将其全部捐赠，完成他最后的善举。', imageUrl: 'memento5.jpg' },
]);

// A Set to efficiently track which mementos (by levelId) have been unlocked.
const unlockedMementos = reactive(new Set()); 
// =======================================================

// One-sentence summaries for NPC profiles
const npcSummaries = {
  Agent1: '一位勤俭的退休工人，因固守旧习、忽视健康而抱憾离世，未能见证儿孙的未来。',
  Agent2: '一位沉溺于安乐窝的年轻插画师，将久坐不动视为养生，最终因忽视身体的警报而英年早逝。',
  Agent3: '一位将身体视为硬件的顶尖程序员，为攻克技术难关而透支生命，最终在项目成功时“系统崩溃”。',
  Agent4: '一位信奉“烟酒铺路”的销售总监，用健康换取事业的辉煌，却在功成名就时被病魔击倒。',
  Agent5: '一位试图用山珍海味弥补童年健康亏欠的慈善家，因错误的养生执念而重蹈了命运的覆辙。'
};
// Static data for character profiles.
const playerProfile = reactive({
  name: '见习死神(你)',
  info: '一位意志坚定但经验尚浅的死神，渴望证明自己的价值。'
});
const mentorProfile = { name: '死神导师', info: '一位古老而智慧的死神，洞悉一切，在此为你引路。', avatarUrl: '/Mentor.jpg' };

// Centralized store for all chat histories. Using a single reactive object
// ensures that chat logs are preserved when switching between different views.
const chatHistories = reactive({
  Agent1: [],
  Agent2: [],
  Agent3: [],
  Agent4: [],
  Agent5: [],
  Mentor: [],
});

// Backend API URL
const API_BASE_URL = '/api'; // Use a relative path for the proxy


// ===============================================================
// COMPUTED PROPERTIES (NEW)
// For dynamically deriving state for the UI.
// ===============================================================
const completedLevelsCount = computed(() => levels.filter(level => level.status === 'Completed').length);
const assessmentProgress = computed(() => (completedLevelsCount.value / levels.length) * 100);
const profilePicture = computed(() => playerRank.value === 'Apprentice' ? 'Novice.jpg' : 'Professional.jpg');
const rankTitle = computed(() => playerRank.value === 'Apprentice' ? '见习死神' : '专业死神');

// ===============================================================
// 格式化函数，用于将 Markdown 加粗语法转为 HTML
// ===============================================================
const formatMessage = (text) => {
  if (!text) return '';
  // 使用正则表达式查找所有 **text** 格式的字符串
  // 并将其替换为 <strong>text</strong> HTML 标签
  // /g 标志表示全局替换，处理一条消息中的所有匹配项
  // (.+?) 表示非贪婪匹配，防止 " **a** b **c** " 匹配成一个整体
  return text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
};

// --- Mentor Consultation State (NEW) ---
const MENTOR_CONSULTATION_GOAL = 3;
const mentorConsultations = ref(0); // Tracks mentor consultations for the current level.

const isSubmitUnlocked = computed(() => mentorConsultations.value >= MENTOR_CONSULTATION_GOAL);

const submitButtonText = computed(() => {
  if (isEvaluating.value) return '洞察中...';
  if (isSubmitUnlocked.value) return '送入\n轮回';
  return `需请教\n(${mentorConsultations.value}/${MENTOR_CONSULTATION_GOAL})`;
});

// ===============================================================
// LOGGING FUNCTIONALITY
// ===============================================================

/**
 * (New) Sends a log event to the backend.
 * This is a "fire-and-forget" function.
 * @param {string} event - The name of the event (e.g., 'player_sends_message').
 * @param {object} data - An object containing event-specific data.
 */
const logEvent = async (event, data) => {
  // Do not log if the session has not been initialized
  if (!sessionLogId.value) {
    console.warn("Logging skipped: sessionLogId not set yet.");
    return;
  }

  const logPayload = {
    sessionLogId: sessionLogId.value,
    userId: userId.value, // Keep original userId for reference
    timestamp: Date.now(),
    event: event,
    data: data || {}, // Ensure data is always an object
  };

  try {
    // We don't need to wait for the response (fire-and-forget)
    fetch(`${API_BASE_URL}/log01`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(logPayload),
      // keepalive: true // Useful for sending logs when page is closing, optional for now
    }).catch(error => {
      // Log errors to console if logging fails, but don't interrupt the user
      console.error('Failed to send log:', error);
    });
  } catch (error) {
    console.error('Error in logEvent function:', error);
  }
};

// --- 新增：语音识别函数 ---
/**
 * 切换录音状态
 * @param {string} recipientId - 接收者ID（用于后续发送，此处仅用于识别上下文）
 */
const toggleRecording = async (recipientId) => {
  // 防止重复点击
  if (isPreparing.value) return;

  if (!isRecording.value) {
    // ================= 开始录音流程 =================
    logEvent('voice_input', {
      context: currentPage.value, 
      recipientId: recipientId
    });

    try {
      isPreparing.value = true; // UI显示加载中(黄色)

      // 1. 【关键修复】录音前暂停 BGM
      // 这有两个作用：防止回声消除切掉你的开头；减轻系统音频路由切换的压力
      if (bgmPlayer.value && !bgmPlayer.value.paused) {
        bgmPlayer.value.pause();
        wasBgmPlaying.value = true; // 记住刚才在播放
      } else {
        wasBgmPlaying.value = false;
      }

      // 2. 获取麦克风流
      // 移除 sampleRate 限制以兼容 iOS
      const constraints = {
        audio: { echoCancellation: true, noiseSuppression: true }
      };
      const stream = await navigator.mediaDevices.getUserMedia(constraints);

      // 3. 格式检测
      let mimeType = '';
      if (MediaRecorder.isTypeSupported('audio/mp4')) {
        mimeType = 'audio/mp4'; 
      } else if (MediaRecorder.isTypeSupported('audio/webm;codecs=opus')) {
        mimeType = 'audio/webm;codecs=opus';
      } else if (MediaRecorder.isTypeSupported('audio/webm')) {
        mimeType = 'audio/webm';
      }

      const options = { audioBitsPerSecond: 64000 };
      if (mimeType) options.mimeType = mimeType;
      
      mediaRecorder.value = new MediaRecorder(stream, options);
      audioChunks.value = [];
      mediaRecorder.value.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) audioChunks.value.push(event.data);
      };

      mediaRecorder.value.onstop = async () => {
        const finalType = mediaRecorder.value.mimeType || mimeType || 'audio/webm';
        const audioBlob = new Blob(audioChunks.value, { type: finalType });
        await sendAudioForTranscription(audioBlob);
        
        // 停止音轨
        stream.getTracks().forEach(track => track.stop());

        // 4. 【关键修复】录音结束后恢复 BGM
        if (wasBgmPlaying.value && bgmPlayer.value) {
          // 稍微延迟一点点，等系统从“录音模式”切回“媒体模式”
          setTimeout(() => {
            bgmPlayer.value.play().catch(e => console.warn("BGM自动恢复失败", e));
          }, 300);
        }
      };

      // 启动录音机
      mediaRecorder.value.start(1000); 

      // 5. 【核心黑科技】人为制造“安全缓冲”，确保录音稳定开始
      await new Promise(resolve => setTimeout(resolve, 600));

      // --- 真正的交互反馈 ---
      isPreparing.value = false; 
      isRecording.value = true;  // 按钮变红
      isSendButtonDisabled.value = true;
      
      if (navigator.vibrate) navigator.vibrate(50); // 震动反馈
      
      console.log(`录音已稳定开启 (Delay: 600ms)`);

    } catch (err) {
      // 出错恢复逻辑
      isPreparing.value = false;
      isRecording.value = false;
      // 如果出错，也要把音乐放回来
      if (wasBgmPlaying.value && bgmPlayer.value) bgmPlayer.value.play();
      
      let errorMessage = "无法访问麦克风。请刷新页面后重试。";
      console.error("录音启动失败:", err);

      if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
        errorMessage = "您拒绝了麦克风权限。";
      } else if (err.name === 'OverconstrainedError') {
        errorMessage = "录音参数不兼容。";
      }
      alert(errorMessage);
    }

  } else {
    // ================= 停止录音流程 =================
    if (mediaRecorder.value && mediaRecorder.value.state !== 'inactive') {
      mediaRecorder.value.stop();
    }
    isRecording.value = false;
    isPreparing.value = false; 
    
    if (navigator.vibrate) navigator.vibrate([50, 50, 50]); 
    console.log("录音结束");
  }
};

/**
 * 上传音频并获取识别文本，识别期间禁用输入框，识别后追加到原有内容末尾
 * @param {Blob} audioBlob - 录音生成的 Blob
 */
const sendAudioForTranscription = async (audioBlob) => {

  // record the audio blob size for debugging
  console.log(`Uploading audio blob. Size: ${(audioBlob.size / 1024).toFixed(2)} KB, Type: ${audioBlob.type}`);

  // 1. 保存当前输入内容
  const originalValue = playerInput.value;
  const textarea = document.querySelector('.chat-textarea');

  // 设置提示文本并禁用输入
  playerInput.value = originalValue + "……\n[🎙️语音识别中……]";
  if (textarea) {
    textarea.disabled = true;
    // 等待 Vue 更新 DOM 后再调整高度
    await nextTick();
    autoResize(textarea);
    textarea.scrollTop = textarea.scrollHeight; // 自动滚动到底部
  }

  const formData = new FormData();
  
  // 修改：根据 Blob 的 type 决定文件扩展名
  // iOS 录制的是 mp4，必须传 .mp4 或 .m4a 后缀，否则后端 ffmpeg/whisper 可能无法正确探测格式
  let extension = 'webm';
  if (audioBlob.type.includes('mp4')) {
    extension = 'mp4';
  } else if (audioBlob.type.includes('wav')) {
    extension = 'wav';
  }
  
  formData.append('audio_file', audioBlob, `recording.${extension}`);

  try {
    const response = await fetch(`${API_BASE_URL}/STT`, {
      method: 'POST',
      body: formData,
    });
    
    // ... (后续逻辑保持不变) ...
    const recognizedText = await response.text();
    // LOG MODIFICATION: Log successful transcription result with text
    logEvent('voice_transcription_result', { success: true, text: recognizedText });

    // 设置最终识别文本
    playerInput.value = originalValue + recognizedText;
    if (textarea) {
      await nextTick(); // 等待内容渲染
      autoResize(textarea);
    }
  } catch (error) {
    console.error("语音识别失败:", error);
    // LOG ADDITION: Log transcription failure
    logEvent('voice_transcription_result', { success: false, error: error.message });

    playerInput.value = originalValue + `[语音识别失败: ${error.message}]`;
    if (textarea) {
      await nextTick();
      autoResize(textarea);
    }
  } finally {
    // 恢复输入框
    if (textarea) {
      textarea.disabled = false;
      await nextTick();
      autoResize(textarea);
      textarea.focus();
    }
    // 恢复发送按钮可用性
    isSendButtonDisabled.value = false;
  }
};

// ===============================================================
// AUTO SCROLL TO BOTTOM FUNCTIONALITY
// ===============================================================

/**
 * 滚动聊天窗口到底部
 */
const scrollToBottom = () => {
  const chatContainer = document.querySelector('.chat-history');
  if (chatContainer) {
    chatContainer.scrollTop = chatContainer.scrollHeight;
  }
};

// 监听聊天记录变化，有新消息时自动滚动到底部
watch(chatHistories, () => {
  nextTick(() => scrollToBottom());
}, { deep: true });

// 监听页面切换，进入聊天界面时自动滚动到底部
watch(currentPage, (newPage) => {
  logEvent('navigate_to_page', { page: newPage });// Log page navigation event

  if (['npcChat', 'mentorChat'].includes(newPage)) {
    nextTick(() => scrollToBottom());
  }
});

// ===============================================================
// LIFECYCLE HOOKS & EVENT LISTENERS (NEW & MODIFIED)
// ===============================================================

// --- 1. In-App Back Navigation ---
/**
 * Handles the browser's back button/gesture.
 * <!-- MODIFIED --> This is now the central handler for all back actions,
 * prioritizing closing modals over navigating pages.
 */
const handlePopState = () => {
  // --- ADDED: Modal closing logic, ordered by likelihood of being open ---
  // The back action should always close the topmost UI element first.

  // If the image viewer is open, close it.
  if (showImageViewerModal.value) {
    showImageViewerModal.value = false;
    return; // Stop further processing
  }

  // If the feedback modal is open, trigger its close logic. This is CRITICAL.
  // We must call the full handler to ensure level completion is processed.
  if (showFeedbackModal.value) {
    handleFeedbackClose();
    return;
  }
  
  // If the memento award modal is open, trigger its close logic.
  if (showMementoAwardModal.value) {
    handleMementoAwardClose();
    return;
  }

  // Handle other, simpler modals.
  if (showAssessmentModal.value) {
    closeAssessmentModal();
    return;
  }
  if (showMementoDetailModal.value) {
    closeMementoDetailModal();
    return;
  }
  if (showLevelInfoModal.value) {
    closeLevelInfoModal();
    return;
  }
  if (showProfileModal.value) {
    closeProfileModal();
    return;
  }

  // --- Fallback to existing page navigation logic if no modals are open ---
  // If we are on a "detail" page, intercept the back action
  // and perform an in-app navigation instead of exiting the app.
  if (currentPage.value === 'npcChat') {
    goBackToLevels();
  } else if (currentPage.value === 'mentorChat') {
    goBackFromMentor();
  }
};

// --- 2. Prevent Accidental Exit ---
/**
 * Shows a confirmation dialog before the user leaves the page.
 * @param {BeforeUnloadEvent} event
 */
const handleBeforeUnload = (event) => {
  // Only show the prompt if the game has started.
  if (currentPage.value !== 'start') {
    event.preventDefault();
    // Modern browsers ignore the custom message for security reasons,
    // but assigning a value is required to trigger the prompt.
    event.returnValue = '';
  }
};

onMounted(async () => {
  if (bgmPlayer.value) {
    bgmPlayer.value.volume = 0.5; // Set initial volume
  }

  // Automatically show the User ID modal on the start page.
  if (currentPage.value === 'start') {
    showUserIdModal.value = true;
  }

  // Fetch all level info once on mount
  try {
    const res = await fetch(`${API_BASE_URL}/level-info`);
    const level_infos = await res.json();
    levels.forEach(level => {
      level.info = level_infos[level.id] || 'Info not available.';
    });
  } catch (error) {
    console.warn('Failed to load level info:', error);
    levels.forEach(level => {
      level.info = 'Info not available.';
    });
  }

  // Add event listeners for mobile UX enhancements
  window.addEventListener('popstate', handlePopState);
  window.addEventListener('beforeunload', handleBeforeUnload);
});

onUnmounted(() => {
  // Clean up event listeners to prevent memory leaks
  window.removeEventListener('popstate', handlePopState);
  window.removeEventListener('beforeunload', handleBeforeUnload);
});

// ===============================================================
// API SIMULATION & REAL API CALLS
// ===============================================================

/**
 * Calls the real evaluator API to get feedback on the conversation.
 * @param {string} agentId - The ID of the agent whose conversation is being evaluated.
 * @returns {Promise<object>} A promise that resolves to the evaluation result.
 */
const getEvaluation = async (agentId) => {
  console.log(`Submitting chat with ${agentId} for evaluation.`);
  
  // Find the current level info
  const currentLevel = levels.find(level => level.id === agentId);
  if (!currentLevel) {
    throw new Error(`Level ${agentId} not found`);
  }

  // Convert level info to the format expected by backend
  const levelInfo = {
    soul_name: currentLevel.name,
    soul_info: currentLevel.info
  };

  // Convert chat history to the format expected by backend
  const chatHistory = chatHistories[agentId].map(message => ({
    role: message.sender === 'player' ? 'player' : currentLevel.name,
    content: message.text
  }));

  try {
    const response = await fetch(`${API_BASE_URL}/evaluator`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        agent_id: agentId,
        level_info: levelInfo,
        chatHistory: chatHistory,
        thread_id: currentThreadId.value
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    
    // Determine success based on final_lifespan
    const success = data.final_lifespan >= 80;
    
    return {
      success: success,
      data: {
        name: currentLevel.name,
        final_lifespan: data.final_lifespan,
        life_synopsis: data.life_synopsis,
        key_feedback: data.key_feedback,
        message: success ? '引导成功。TA已领悟生命真谛，将带着这份智慧开启新生。' : '引导效果不足。建议咨询导师，获取健康知识与策略支持。'
      }
    };

  } catch (error) {
    console.error('Evaluation API failed:', error);
    // Return error feedback
    return {
      success: false,
      data: {
        name: 'Error',
        final_lifespan: 'Error',
        life_synopsis: 'Error',
        key_feedback: 'Error',
        message: '与彼岸的连接中断，轮回失败，请稍后再试。'
      }
    };
  }
};

// ===============================================================
// PAGE NAVIGATION & INTERACTION LOGIC
// Functions that handle user actions and control the application flow.
// ===============================================================

/**
 * Validates and confirms the user ID entered in the initial modal.
 */
const confirmUserId = () => {
  const regex = /^[a-zA-Z0-9]+$/;
  const trimmedInput = userIdInput.value.trim();

  if (trimmedInput.length >= 3 && regex.test(trimmedInput)) {
    userId.value = trimmedInput;
    sessionLogId.value = `${trimmedInput}_${Date.now()}`; // Generate the unique session log ID here
    showUserIdModal.value = false;
    userIdError.value = '';
    console.log(`User ID set to: ${userId.value}`);
    console.log(`Session Log ID set to: ${sessionLogId.value}`); // Log to console for debugging
    logEvent('session_start', {}); // Log session start event
  } else {
    userIdError.value = '最少3个字符，仅限英文或数字。';
  }
};

/**
 * Transitions from the start page to the story page.
 */
const startGame = () => {
  currentPage.value = 'storyPage';
  // Attempt to play background music (may be blocked by browser)
  if (bgmPlayer.value && bgmPlayer.value.paused) {
    bgmPlayer.value.play().catch(error => {
      console.warn("BGM 播放失败，通常是由于用户尚未与页面交互。这是正常行为。", error);
    });
  }
};

/**
 * NEW: Navigates from the story page to the tutorial page.
 */
const goToTutorial = () => {
  currentPage.value = 'tutorialPage';
};

/**
 * Navigates from the tutorial page to the level selection menu.
 * MODIFIED: Now handles returning to a previous page (like 'mePage') if set.
 */
const goToLevelSelect = () => {
  // If we came from another page (like 'mePage'), go back there.
  if (previousPage.value) {
    currentPage.value = previousPage.value;
    previousPage.value = ''; // Reset for normal navigation later
  } else {
    // Otherwise, proceed to level select as normal after the initial tutorial.
    currentPage.value = 'levelSelect';
  }
};

/**
 * Shows the help pages (story & tutorial) from another page.
 */
const showHelp = () => {
  previousPage.value = currentPage.value; // Store the current page ('mePage')
  currentPage.value = 'storyPage';        // Start the help flow
};

/**
 * Handles the selection of a level from the list.
 * @param {object} level - The level object that was clicked (excluding feedback button).
 */
const selectLevel = async (level) => {
  // Only allow entering chat for uncompleted levels that are unlocked
  if (level.status === 'Locked') {
    alert('此关卡暂未解锁，请先完成前置关卡。');
    return;
  }
  if (level.status === 'Completed') {
    // Do nothing - 已完成的关卡不应该重新进入。
    return;
  }
  
  // --- In-App Back Navigation: Push a state to the history stack ---
  history.pushState(null, '');

  currentNpc.value = level;
  
  // 1. 立即切换页面，这将触发 navigate_to_page 日志，保证了正确的log顺序
  currentPage.value = 'npcChat';

  // 2. 判断是否是一次全新的挑战
  if (!chatHistories[level.id] || chatHistories[level.id].length === 0) {
      // 3. 如果是新挑战，生成唯一的 threadId 并记录 challenge_start 事件
      currentThreadId.value = `${userId.value}_${level.id}_${Date.now()}`;
      console.log(`New chat session started with thread_id: ${currentThreadId.value}`);
      
      logEvent('challenge_start', {
        levelId: level.id,
        levelTitle: level.title,
        threadId: currentThreadId.value
      });

      // 然后异步获取初始问候语
      try {
        const response = await fetch(`${API_BASE_URL}/start-chat/${level.id}`);
        if (!response.ok) throw new Error('Failed to fetch initial greeting.');
        const data = await response.json();
        chatHistories[level.id] = [{ sender: 'npc', text: data.greeting }];
        
        // 记录问候语消息
        logEvent('npc_sends_message', {
          senderId: level.id,
          text: data.greeting
        });

      } catch (error) {
        console.error(error);
        chatHistories[level.id] = [{ sender: 'npc', text: '错误：无法连接到灵魂，请重试。' }];
      }
      
      // 首次进入时，显示关卡信息
      if (!visitedLevels[level.id]) {
        openLevelInfoModal();
        visitedLevels[level.id] = true;
      }
  }
};

/**
 * Shows the last feedback for a level
 * @param {object} level - The level object to show feedback for
 */
const showLevelFeedback = (level) => {
  logEvent('view_past_feedback', { levelId: level.id }); // Log feedback view event
  Object.assign(feedbackData, level.lastFeedback);
  history.pushState(null, ''); // <!-- ADDED --> Add history entry for the modal
  showFeedbackModal.value = true;
};

/**
 * Navigates from a chat page back to the level selection menu.
 */
const goBackToLevels = () => {
  currentPage.value = 'levelSelect';
  currentNpc.value = null;
};

/**
 * Navigates to the Mentor chat page, remembering the previous page.
 */
const goToMentorChat = async () => {
  // --- In-App Back Navigation: Push a state to the history stack ---
  history.pushState(null, '');

  previousPage.value = currentPage.value;

  // 1. 立即切换页面，保证 navigate_to_page 日志先行记录
  currentPage.value = 'mentorChat';
  
  // 如果 mentor 聊天记录为空，从后端获取初始问候语
  if (!chatHistories.Mentor || chatHistories.Mentor.length === 0) {
    try {
      const response = await fetch(`${API_BASE_URL}/mentor/greet`);
      if (!response.ok) throw new Error('Failed to fetch mentor greeting.');
      const data = await response.json();
      chatHistories.Mentor = [{ sender: 'npc', text: data.greeting }];
      
      // Log the Mentor's greeting message event
      logEvent('npc_sends_message', {
        senderId: 'Mentor',
        text: data.greeting
      });

    } catch (error) {
      console.error('Failed to fetch mentor greeting:', error);
      // Fallback greeting
      chatHistories.Mentor = [{ sender: 'npc', text: 'ERROR: Failed to connect to mentor system. Please refresh and try again.' }];
    }
  }
  
  // 生成 mentor 专用的 thread_id（如果还没有的话）
  if (!mentorThreadId.value) {
    mentorThreadId.value = `${userId.value}_mentor_${Date.now()}`;
    console.log(`Mentor thread_id initialized: ${mentorThreadId.value}`);
  }
};

/**
 * Returns from the Mentor chat to the page the user was on before.
 */
const goBackFromMentor = () => {
  currentPage.value = previousPage.value || 'levelSelect';
};

/**
 * 自动调整 textarea 高度以适应内容
 * @param {HTMLTextAreaElement} textarea - 触发事件的 textarea 元素
 */
const autoResize = (textarea) => {
  textarea.style.height = 'auto'; // 重置高度
  textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px'; // 最大120px
};

/**
 * Sends a message from the player to the specified recipient (NPC or Mentor).
 * MODIFIED: Implemented a robust idle timeout for streaming responses to prevent stalls.
 * @param {string} recipientId - The ID of the recipient (e.g., 'Agent1', 'Mentor').
 */
const sendMessage = async (recipientId) => {
  // 1. 防止空消息或重复点击
  if (!playerInput.value.trim() || isSendButtonDisabled.value) return;

  const messageText = playerInput.value;
  
  // 2. 清空输入框并锁定按钮
  playerInput.value = '';
  isSendButtonDisabled.value = true;
  
  // Log message
  logEvent('player_sends_message', {
    recipientId: recipientId,
    text: messageText,
  });
  
  // 推入玩家消息
  chatHistories[recipientId].push({ sender: 'player', text: messageText });

  nextTick(() => { 
    const textarea = document.querySelector('.chat-textarea');
    if (textarea) autoResize(textarea);
    scrollToBottom();
  });

  // 3. 推入 NPC 空白占位气泡 (这是你想要的，初始为空)
  chatHistories[recipientId].push({ sender: 'npc', text: '' });
  const messageIndex = chatHistories[recipientId].length - 1;

  // 4. 设置健壮的超时控制逻辑
  const controller = new AbortController();
  let idleTimeoutId; // 用于存储“空闲超时”计时器的ID

  /**
   * 启动或重置一个15秒的空闲超时计时器。
   * 如果在15秒内没有接收到任何新的数据块，此计时器将触发并中止fetch请求。
   */
  const resetIdleTimeout = () => {
    clearTimeout(idleTimeoutId); // 清除上一个计时器
    idleTimeoutId = setTimeout(() => {
      console.error("Stream idle timeout reached after 15 seconds. Aborting request.");
      controller.abort(); // 触发中止信号
    }, 15000); // 设置15秒的空闲超时
  };

  try {
    let response;
    
    // --- 导师 (Mentor) 逻辑 ---
    if (recipientId === 'Mentor') {
       if (mentorConsultations.value < MENTOR_CONSULTATION_GOAL) {
          mentorConsultations.value++;
       }
       // 获取上下文 ID
       let contextAgentId = null;
       if (currentNpc.value) {
         contextAgentId = currentNpc.value.id;
       } else {
         const activeLevel = levels.find(l => l.status !== 'Completed');
         contextAgentId = activeLevel ? activeLevel.id : (levels.length > 0 ? levels[levels.length - 1].id : null);
       }

       response = await fetch(`${API_BASE_URL}/mentor`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: messageText,
          thread_id: mentorThreadId.value,
          agent_id: contextAgentId
        }),
        signal: controller.signal // 绑定超时信号
      });
    } 
    // --- 普通 NPC 逻辑 ---
    else {
      response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          agent_id: recipientId,
          text: messageText,
          thread_id: currentThreadId.value,
        }),
        signal: controller.signal // 绑定超时信号
      });
    }

    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
    if (!response.body) throw new Error('Response body is null.');

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    
    resetIdleTimeout(); // 在开始读取数据流之前，启动第一个空闲计时器

    while (true) {
      const { value, done } = await reader.read();

      if (done) {
        clearTimeout(idleTimeoutId); // 数据流正常结束，清除计时器
        break;
      }
      
      // 成功接收到一个数据块，立即重置空闲计时器
      resetIdleTimeout();

      const chunk = decoder.decode(value, { stream: true });
      // 直接追加内容
      chatHistories[recipientId][messageIndex].text += chunk;
      nextTick(() => scrollToBottom());
    }

    // Log complete
    logEvent('npc_sends_message', {
      senderId: recipientId,
      text: chatHistories[recipientId][messageIndex].text
    });

  } catch (error) {
    console.error('Chat failed:', error);
    
    // 只有出错时，才把空白气泡改成错误提示
    // 这样用户就知道刚才那次对话作废了，需要重发
    let errorMsg = '（网络连接中断，请重试）';
    if (error.name === 'AbortError') {
      errorMsg = '（响应超时，请检查网络或重试）';
    }

    chatHistories[recipientId][messageIndex].text = errorMsg;

  } finally {
    // 5. 无论如何，解锁按钮，让你能重新点发送
    clearTimeout(idleTimeoutId); // 确保在函数退出时，无论成功或失败，都清除计时器以防内存泄漏
    isSendButtonDisabled.value = false;
  }
};

/**
 * Submits the current NPC conversation for evaluation using real API.
 */
const submitForFeedback = async () => {
  // --- NEW: Check if mentor consultation goal is met ---
  if (!isSubmitUnlocked.value) {
    // 修改后：引导式交互，询问是否跳转
    const confirmJump = window.confirm(
      `轮回通道暂未开启。\n\n完成引导前，需先向【导师】请教至少 ${MENTOR_CONSULTATION_GOAL} 次，获取足够依据。\n\n是否现在前往咨询导师？`
    );
    if (confirmJump) {
      goToMentorChat();
    }
    return; // Stop execution if not unlocked
  }
  // 点击 Submit 时弹出确认框，防止误操作
  if (!window.confirm('确认要提交吗？')) {
    return; // 用户点击"取消"，直接终止
  }
  
  // Log the submission event
  logEvent('level_submit', { 
    levelId: currentNpc.value.id,
    threadId: currentThreadId.value
  });

  isEvaluating.value = true;
  
  try {
    const result = await getEvaluation(currentNpc.value.id);

    // Log the evaluation result event
    logEvent('evaluation_result', {
      levelId: currentNpc.value.id,
      threadId: currentThreadId.value,
      result: { ...result.data, success: result.success } // 复制一份完整结果
    });

    Object.assign(feedbackData, result.data);
    feedbackData.success = result.success;
  } catch (error) {
    console.error('Evaluation failed:', error);
    // Set error feedback data
    Object.assign(feedbackData, {
      success: false,
      name: 'Error',
      final_lifespan: 'Error',
      life_synopsis: 'Error',
      key_feedback: 'Error',
      message: 'Evaluation failed. Please try again.'
    });
  } finally {
    isEvaluating.value = false;
    history.pushState(null, ''); // <!-- ADDED --> Add history state BEFORE showing the modal
    showFeedbackModal.value = true;
  }
};

/**
 * MODIFIED: Handles the logic after the user clicks "OK" on the feedback modal.
 * Now triggers the memento award flow on success.
 */
const handleFeedbackClose = () => {
  showFeedbackModal.value = false;
  
  if (!currentNpc.value) { // <!-- ADDED --> Safety check in case the underlying page has changed
    console.warn("handleFeedbackClose called without a currentNpc. Aborting state update.");
    return;
  }
  
  const currentIndex = levels.findIndex(level => level.id === currentNpc.value.id);
  if (currentIndex === -1) return;

  // Always save the most recent feedback regardless of success or failure
  levels[currentIndex].lastFeedback = { ...feedbackData };
    
  if (feedbackData.success) {
    logEvent('level_complete', { levelId: currentNpc.value.id }); // Log level completion event
    levels[currentIndex].status = 'Completed';

    // --- NEW: Reset counter after successful completion ---
    mentorConsultations.value = 0;
    
    // Unlock next level (if exists)
    const nextLevelIndex = currentIndex + 1;
    if (nextLevelIndex < levels.length) {
      levels[nextLevelIndex].status = 'Unlocked';
    }
    
    // --- NEW MEMENTO LOGIC ---
    // Find the corresponding memento for the completed level.
    const memento = mementos.find(m => m.levelId === currentNpc.value.id);
    if (memento) {
      unlockedMementos.add(memento.levelId);
      currentMemento.value = memento;
      history.pushState(null, ''); // <!-- ADDED --> Add history state for the award modal
      showMementoAwardModal.value = true; // Show the award modal instead of going back directly.
    } else {
      // Fallback if no memento is found (should not happen with current setup).
      goBackToLevels();
    }
    // -------------------------

  } else {
    // On failure: ask user whether to continue or restart
    const shouldContinue = window.confirm(
      '您希望"继续对话"还是"重新挑战"？\n\n确定 = 继续对话（保留记录）\n取消 = 重新挑战（清空记录）'
    );
      
    if (!shouldContinue) {
      // LOG ADDITION: Log user's choice to restart
      logEvent('level_fail_choice', { levelId: currentNpc.value.id, choice: 'restart' });
      // User chose to restart: reset the chat history for this level.
      chatHistories[currentNpc.value.id] = [];
      goBackToLevels();
    } else {
      // LOG ADDITION: Log user's choice to continue
      logEvent('level_fail_choice', { levelId: currentNpc.value.id, choice: 'continue' });
      // If user chose to continue (clicked 确定), do nothing.
    }
  }
};

/**
 * NEW: Handles closing the memento award modal.
 * After closing, it navigates back to the level list and shows the "new level unlocked" alert.
 */
const handleMementoAwardClose = async () => {
  // LOG ADDITION: Log that the user has acknowledged receiving the memento.
  logEvent('memento_acknowledged', {
    levelId: currentMemento.value.levelId,
    mementoId: currentMemento.value.id
  });

  showMementoAwardModal.value = false;
  
  const justCompletedLevelId = currentMemento.value.levelId;
  const completedIndex = levels.findIndex(l => l.id === justCompletedLevelId);
  const nextLevelIndex = completedIndex + 1;

  // Go back to the level list page first.
  goBackToLevels();

  // Wait for Vue's next DOM update cycle to ensure the page has transitioned.
  await nextTick();
  
  // Use setTimeout to push the alert to the next event loop cycle,
  // giving the browser time to render the page changes first.
  if (nextLevelIndex < levels.length && levels[completedIndex].status === 'Completed') {
    setTimeout(() => {
      alert('新的关卡已解锁！');
    }, 50); // A small delay is enough
  }
};

/**
 * 重置 Mentor 聊天记录和 Mentor thread_id
 */
const resetMentorChat = async () => {
  // 清空聊天记录
  chatHistories.Mentor = [];
  
  // 生成新的 thread_id
  mentorThreadId.value = `${userId.value}_mentor_${Date.now()}`;
  console.log(`Mentor chat reset with new thread_id: ${mentorThreadId.value}`);
  
  logEvent('mentor_chat_reset', {});// Log mentor chat reset event

  // 重新获取问候语
  try {
    const response = await fetch(`${API_BASE_URL}/mentor/greet`);
    if (!response.ok) throw new Error('Failed to fetch mentor greeting.');
    const data = await response.json();
    chatHistories.Mentor = [{ sender: 'npc', text: data.greeting }];
    // Log the Mentor's greeting message event
    logEvent('npc_sends_message', {
      senderId: 'Mentor',
      text: data.greeting
    });
  } catch (error) {
    console.error('Failed to fetch mentor greeting:', error);
    // Fallback greeting
    chatHistories.Mentor = [{ sender: 'npc', text: 'ERROR: Failed to connect to mentor system. Please refresh and try again.' }];
  }
};


/**
 * NEW: Checks if all levels are completed and shows the appropriate feedback.
 */
const submitForAssessment = () => {
  const allCompleted = levels.every(level => level.status === 'Completed');
  // LOG ADDITION: Log the assessment submission attempt and its outcome.
  logEvent('final_assessment_submit', { success: allCompleted });

  if (allCompleted) {
    history.pushState(null, ''); // <!-- ADDED --> Add history entry for the modal
    showAssessmentModal.value = true;
  } else {
    alert('时机未到。请先完成所有挑战，继续努力吧！');
  }
};


// ===============================================================
// MODAL CONTROL LOGIC
// ===============================================================

const openLevelInfoModal = () => { 
  logEvent('level_info_view', { levelId: currentNpc.value.id }); 
  history.pushState(null, ''); // <!-- ADDED --> Add history entry for the modal
  showLevelInfoModal.value = true; 
};
const closeLevelInfoModal = () => { showLevelInfoModal.value = false; };

/**
 * Displays the profile modal with the correct character's information.
 * @param {'npc' | 'player' | 'mentor'} characterType - The type of character whose profile to show.
 */
const showProfile = (characterType) => {
  if (characterType === 'npc' && currentNpc.value) {
    profileData.name = currentNpc.value.name;
    profileData.info = npcSummaries[currentNpc.value.id];
    profileData.avatar = currentNpc.value.avatarUrl;
  } else if (characterType === 'player') {
    Object.assign(profileData, playerProfile);
    profileData.avatar = profilePicture.value;
  } else if (characterType === 'mentor') {
    Object.assign(profileData, mentorProfile);
    profileData.avatar = mentorProfile.avatarUrl;
  }
  history.pushState(null, '');// Add history entry for the modal
  showProfileModal.value = true;
};
const closeProfileModal = () => { showProfileModal.value = false; };

/**
 * NEW: Shows the memento detail modal when an unlocked memento is clicked on the "Me" page shelf.
 * @param {object} memento - The memento object to display.
 */
const showMementoDetail = (memento) => {
  // LOG ADDITION: Log that the user is viewing a memento's details.
  logEvent('memento_detail_view', {
    levelId: memento.levelId,
    mementoId: memento.id
  });
  currentMemento.value = memento;
  history.pushState(null, ''); // <!-- ADDED --> Add history entry for the modal
  showMementoDetailModal.value = true;
};

/**
 * NEW: Closes the memento detail modal.
 */
const closeMementoDetailModal = () => {
  showMementoDetailModal.value = false;
};

/**
 * NEW: Closes the final assessment modal and updates the player's rank.
 */
const closeAssessmentModal = () => {
  playerRank.value = 'Official'; // Update the player's rank upon acknowledging success.
  // Update the player's profile name and info as well.
  playerProfile.name = '专业死神(你)';
  playerProfile.info = '你已证明自己的能力，成为一名真正的死神，负责引导迷途的灵魂走向新生。';
  showAssessmentModal.value = false;
};

/**
 * NEW: Opens the full-screen image viewer.
 * @param {string} url - The URL of the image to display.
 */
const openImageViewer = (url) => {
  imageViewerUrl.value = url;
  showImageViewerModal.value = true;
  // Push a state to browser history to handle the back button
  history.pushState(null, '');
};

/**
 * NEW: Closes the full-screen image viewer.
 * This is now triggered by clicking the overlay. It goes back in history,
 * which then triggers the 'popstate' event handler to actually hide the modal.
 */
const closeImageViewer = () => {
  // <!-- MODIFIED --> Check if modal is actually open before going back to prevent extra back actions
  if (showImageViewerModal.value) {
    history.back();
  }
};

// ===============================================================
// BGM PLAYLIST LOGIC
// ===============================================================
const bgmPlayer = ref(null); // Ref to the <audio> element
const bgmPlaylist = ['/music01.m4a', '/music02.m4a', '/music03.m4a'];
const currentTrackIndex = ref(0);

// A computed property that always returns the URL of the current track
const currentTrackSource = computed(() => bgmPlaylist[currentTrackIndex.value]);

// This function is called automatically when a track ends (@ended event)
const playNextTrack = async () => {
  // Move to the next track, and loop back to the beginning if it's the last one
  currentTrackIndex.value = (currentTrackIndex.value + 1) % bgmPlaylist.length;
  
  // Wait for Vue to update the <audio> element's src attribute
  await nextTick();

  // Now that the src is updated, play the new track
  if (bgmPlayer.value) {
    bgmPlayer.value.play().catch(error => {
      console.error("无法自动播放下一首BGM:", error);
    });
  }
};
// ===============================================================
</script>

<style>
/* =============================================================== */
/* COLOR VARIABLES - 设计师配色接口 (V2 - HDR增强版) */
/* 在此处修改颜色变量即可全局生效 */
/* =============================================================== */
:root {
  /* 主要背景色 - 保持深邃以增强对比度 */
  --color-bg-primary: #101825;
  --color-bg-secondary: #181f29;
  --color-bg-tertiary: #192d3e;
  --color-bg-dark: #0B0F14;
  --color-bg-darker: #0A0D12;

  /* 强调色 - 暖沙金系 (HDR增强: 提高亮度和饱和度) */
  --color-accent-primary: #DDC57E;  
  --color-accent-secondary: #E8D28F;
  --color-accent-light: #F5E3A0;    
  --color-accent-dark: #B8A266;    
  
  /* 辅助色 - 幽光青色系 (HDR增强: 提高亮度和饱和度) */
  --color-auxiliary-primary: #40C0C0;   
  --color-auxiliary-secondary: #36A8A8; 
  --color-auxiliary-dark: #2E8B8B;      
  --color-auxiliary-light: #50E0E0;     
  
  /* 文字颜色 (HDR增强: 提高主文字亮度，拉开对比) */
  --color-text-primary: #DCE4EC;    
  --color-text-secondary: #9098A3;
  --color-text-muted: #6E7681;
  --color-text-dark: #0D1117;
  --color-text-locked: #7c899e;
  --color-text-extra: #bbe0ff;
  
  /* 状态颜色 (使用新的高亮色) */
  --color-unlocked: var(--color-auxiliary-light);
  --color-locked: #7c899e;
  --color-completed: var(--color-accent-primary);
  --color-error: #F85149;
  --color-recording: #DA3633;
  
  /* 透明度辅助变量 */
  --opacity-glass-high: rgba(255, 255, 255, 0.12);
  --opacity-glass-mid: rgba(255, 255, 255, 0.08);
  --opacity-glass-low: rgba(255, 255, 255, 0.04);
  --opacity-glass-ultra-low: rgba(255, 255, 255, 0.02);
  
  /* 边框颜色*/
  --border-accent: rgba(221, 197, 126, 0.4);
  --border-accent-strong: rgba(221, 197, 126, 0.5);
  --border-accent-stronger: rgba(221, 197, 126, 0.6);
  --border-accent-strongest: rgba(221, 197, 126, 0.7);
  --border-auxiliary: rgba(64, 192, 192, 0.5);
  --border-auxiliary-weak: rgba(64, 192, 192, 0.4);
  --border-auxiliary-strong: rgba(64, 192, 192, 0.6);
  --border-white: rgba(255, 255, 255, 0.3);
  --border-locked: rgba(119, 131, 152, 0.6);
  
  /* 背景颜色（带透明度） */
  --bg-overlay-dark: rgba(0, 0, 0, 0.75);
  --bg-overlay-darker: rgba(0, 0, 0, 0.88);
  --bg-locked: rgba(22, 27, 34, 0.6);
  --bg-locked-secondary: rgba(13, 17, 23, 0.5);
  --bg-completed: rgba(221, 197, 126, 0.15);
  --bg-completed-secondary: rgba(221, 197, 126, 0.1);
  
  /* 阴影颜色 */
  --shadow-accent: rgba(221, 197, 126, 0.3);
  --shadow-accent-strong: rgba(221, 197, 126, 0.4);
  --shadow-accent-stronger: rgba(221, 197, 126, 0.5);
  --shadow-auxiliary: rgba(64, 192, 192, 0.3);
  --shadow-auxiliary-weak: rgba(64, 192, 192, 0.2);
  --shadow-auxiliary-strong: rgba(64, 192, 192, 0.4);
  --shadow-dark: rgba(0, 0, 0, 0.35);
  --shadow-darker: rgba(0, 0, 0, 0.45);
  --shadow-darkest: rgba(0, 0, 0, 0.6);
}

/* =============================================================== */
/* STYLES - 使用颜色变量 */
/* =============================================================== */

/* --- V3: Final Version with Edge Clipping Fixed --- */
.dynamic-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  z-index: 0;
  background-color: #0c0f1a; 
  animation: fadeInBg 2.5s ease-in-out forwards;
}
@keyframes fadeInBg {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* 动画定义保持不变 */
@keyframes scroll-enhanced-1 { 
  0% { background-position: 0 0; } 
  100% { background-position: -440px -880px; }
}
@keyframes scroll-enhanced-2 { 
  0% { background-position: 0 0; } 
  100% { background-position: 360px -360px; }
}
@keyframes scroll-enhanced-3 { 
  0% { background-position: 0 0; } 
  100% { background-position: -320px -640px; }
}

@keyframes opacity-pulse-1 { 0%,100%{opacity:0.8;} 50%{opacity:0.9;} }
@keyframes opacity-pulse-2 { 0%,100%{opacity:0.7;} 50%{opacity:0.85;} }
@keyframes opacity-pulse-3 { 0%,100%{opacity:0.6;} 50%{opacity:0.8;} }

.particles {
  position: absolute;
  top: 0; left: 0;
  width: 100%;
  height: 100%;
  background-repeat: repeat;
  background-position: 0 0;
  will-change: background-position, opacity;
  pointer-events: none;
  mix-blend-mode: screen;
}

/* --- 远景 (Distant Stars & Dust) */
#particles-1 {
  background-image:
    radial-gradient(circle 3px at 15% 20%, rgba(200, 210, 225, 0.5) 30%, transparent 60%),
    radial-gradient(circle 4px at 60% 80%, rgba(185, 195, 205, 0.4) 40%, transparent 70%),
    radial-gradient(circle 2px at 85% 40%, rgba(200, 210, 225, 0.6) 30%, transparent 65%),
    radial-gradient(circle 5px at 30% 55%, rgba(185, 195, 205, 0.45) 40%, transparent 70%),
    radial-gradient(circle 3.5px at 50% 30%, rgba(200, 210, 225, 0.35) 30%, transparent 60%),
    radial-gradient(circle 2.5px at 5% 5%, rgba(185, 195, 205, 0.4) 40%, transparent 70%),
    radial-gradient(circle 3.6px at 5% 90%, rgba(170, 200, 230, 0.3) 30%, transparent 60%),
    radial-gradient(circle 4.4px at 70% 10%, rgba(170, 200, 230, 0.3) 40%, transparent 70%),
    radial-gradient(circle 2.8px at 95% 65%, rgba(170, 200, 230, 0.4) 30%, transparent 60%),
    radial-gradient(circle 4.8px at 25% 75%, rgba(170, 200, 230, 0.35) 40%, transparent 70%);
  background-size: 440px 440px;
  animation: scroll-enhanced-1 53s linear infinite, opacity-pulse-1 19s ease-in-out infinite alternate;
}

/* --- 中景 (Midground Nebula Glow) */
#particles-2 {
  background-image:
    radial-gradient(circle 12px at 10% 10%, rgba(210, 186, 126, 0.35) 40%, transparent 70%),
    radial-gradient(circle 16px at 50% 65%, rgba(210, 186, 126, 0.4) 45%, transparent 75%),
    radial-gradient(circle 8px at 80% 30%, rgba(210, 186, 126, 0.5) 35%, transparent 60%),
    radial-gradient(circle 20px at 35% 85%, rgba(39, 35, 151, 0.45) 50%, transparent 80%),
    radial-gradient(circle 10px at 68% 15%, rgba(210, 186, 126, 0.5) 40%, transparent 70%),
    radial-gradient(circle 14px at 25% 40%, rgba(197, 150, 220, 0.3) 40%, transparent 70%),
    radial-gradient(circle 10px at 88% 12%, rgba(111, 175, 239, 0.4) 30%, transparent 65%),
    radial-gradient(circle 18px at 65% 85%, rgba(155, 150, 220, 0.25) 45%, transparent 75%),
    radial-gradient(circle 9px at 45% 45%, rgba(220, 150, 190, 0.35) 35%, transparent 65%);
  background-size: 360px 360px;
  animation: scroll-enhanced-2 37s linear infinite, opacity-pulse-2 23s ease-in-out infinite alternate;
  animation-delay: -1s;
}

/* --- 近景 (Foreground Embers) */
#particles-3 {
  background-image:
    radial-gradient(circle 22px at 15% 40%, rgba(48, 168, 168, 0.3) 50%, transparent 75%),
    radial-gradient(circle 33px at 53% 57%, rgba(55, 88, 117, 0.3) 55%, transparent 75%),
    radial-gradient(circle 18px at 46% 25%, rgba(26, 116, 176, 0.35) 45%, transparent 70%),
    radial-gradient(circle 44px at 85% 82%, rgba(48, 168, 168, 0.25) 55%, transparent 80%),
    radial-gradient(circle 20px at 30% 75%, rgba(255, 170, 80, 0.2) 40%, transparent 70%),
    radial-gradient(circle 32px at 10% 10%, rgba(255, 170, 80, 0.15) 50%, transparent 75%);
  background-size: 320px 320px;
  animation: scroll-enhanced-3 29s linear infinite, opacity-pulse-3 17s ease-in-out infinite alternate;
  animation-delay: -2s;
}
/* --- End of Dynamic Background --- */


/* --- Basic Reset & Global Styles --- */
* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; }
html, body { height: 100%; overflow: hidden; }
#app-container { width: 100%; height: 100dvh; display: flex; flex-direction: column; position: relative; overflow: hidden; background: linear-gradient(135deg, var(--color-bg-primary) 0%, var(--color-bg-secondary) 50%, var(--color-bg-tertiary) 100%); }
.page { width: 100%; height: 100%; display: flex; flex-direction: column; position: relative; z-index: 1; }
button { cursor: pointer; padding: 10px 15px; border: 1px solid var(--border-accent); border-radius: 5px; background: linear-gradient(135deg, var(--color-bg-tertiary), var(--color-bg-secondary)); color: var(--color-accent-primary); transition: all 0.3s ease; }
button:hover { background: linear-gradient(135deg, var(--color-auxiliary-dark), var(--color-bg-tertiary)); box-shadow: 0 2px 8px var(--shadow-accent); filter: brightness(1.1); /* NEW: 增加悬停亮度 */ }
button:disabled { cursor: not-allowed; opacity: 0.5; background: var(--color-bg-darker); filter: none; }

/* --- 1. Start Page --- */
.start-page { justify-content: center; align-items: center; gap: 20px; background: transparent; }
.start-page-picture { width: 90%; height: 62%; background: linear-gradient(135deg, var(--color-bg-secondary), var(--color-bg-dark)); display: flex; justify-content: center; align-items: center; color: var(--color-accent-primary); font-size: 1.5rem; border: 2px solid var(--border-accent-strong); border-radius: 8px; box-shadow: 0 4px 16px var(--shadow-darker); }
.start-page button { background: linear-gradient(135deg, var(--color-accent-primary), var(--color-accent-secondary)); color: var(--color-text-dark); font-size: 1.2rem; font-weight: bold; padding: 12px 40px; border: none; box-shadow: 0 4px 12px var(--shadow-accent-strong); margin-top: 10px;}
.start-page button:hover { background: linear-gradient(135deg, var(--color-accent-light), var(--color-accent-primary)); transform: translateY(-2px); box-shadow: 0 6px 16px var(--shadow-accent-stronger); filter: brightness(1.05); }
.start-page-title {text-align: center;color: var(--color-accent-primary);font-size: 0.8rem; margin-top: -15px; margin-bottom: -5px; text-shadow: 0 0 6px var(--shadow-accent);}

/* --- NEW: Intro Pages (Story & Tutorial) --- */
.intro-page { justify-content: center; align-items: center; text-align: center; background: transparent; padding: 20px; }
.intro-content { max-width: 500px; display: flex; flex-direction: column; gap: 25px; background: rgba(255, 255, 255, 0.06); padding: 30px; border-radius: 12px; backdrop-filter: blur(12px); border: 1px solid var(--border-auxiliary); max-height: 85vh; overflow-y: auto;}
.intro-content h2 { font-size: 1.5rem; color: var(--color-accent-primary); text-shadow: 0 0 8px var(--shadow-accent); /* NEW: 增加标题光晕感 */ }
.intro-content p { font-size: 1rem; line-height: 1.6; color: var(--color-text-primary); text-align: left; }
.intro-content button { padding: 12px 25px; font-size: 1.1rem; border-radius: 8px; background: linear-gradient(135deg, var(--color-accent-primary), var(--color-accent-secondary)); color: var(--color-text-dark); border: none; align-self: center; font-weight: bold; }
.intro-content button:hover { background: linear-gradient(135deg, var(--color-accent-light), var(--color-accent-primary)); }
.intro-content h3 {color: var(--color-text-primary); align-self: flex-start; margin-bottom: -10px; margin-top: 5px;}
.intro-content h4 {color: var(--color-auxiliary-primary); align-self: flex-start;}

/* --- Main App Structure --- */
.main-app-view { height: 100%; background: transparent; }
.content-view { flex-grow: 1; display: flex; flex-direction: column; overflow: hidden; }
.app-header { display: flex; justify-content: space-between; align-items: center; padding: 10px 15px; background: linear-gradient(135deg, var(--color-bg-secondary), var(--color-bg-dark)); border-bottom: 2px solid var(--border-auxiliary); font-weight: bold; color: var(--color-accent-primary); box-shadow: 0 2px 8px var(--shadow-dark); text-shadow: 0 0 5px var(--shadow-accent); /* NEW: 增加标题光晕感 */ }
.mentor-button-round { border-radius: 20px; padding: 5px 15px; background: linear-gradient(135deg, var(--color-accent-primary), var(--color-accent-secondary)); color: var(--color-text-dark); border: none; font-weight: bold; }
.back-button { font-size: 1.5rem; border: none; background: none; padding: 0 10px 0 0; color: var(--color-accent-primary); display: inline-flex; align-items: center; }
.header-spacer { width: 50px; }
.header-title { display: flex; align-items: center; gap: 10px; }
.info-button { font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; background: linear-gradient(135deg, var(--color-auxiliary-primary), var(--color-bg-tertiary)); color: #fff; border: none; }

/* 基础图标样式 */
.icon-svg {width: 1.7rem;height: 1.7rem;}
/* 按钮内的图标 */
.mic-button .icon-svg,.send-button .icon-svg {width: 1.4rem;height: 1.4rem;}
/* 确保按钮本身有足够大小 */
.mic-button,.send-button {padding: 0;}

/* --- 2. Level List --- */
.level-list { flex-grow: 1; overflow-y: auto; padding: 10px; }
.level-item { display: flex; align-items: center; background: linear-gradient(135deg, var(--opacity-glass-mid), var(--opacity-glass-low)); padding: 15px; margin-bottom: 10px; border: 1px solid var(--border-auxiliary); border-radius: 8px; transition: all 0.3s ease; backdrop-filter: blur(8px); }
.level-item:hover { background: linear-gradient(135deg, var(--opacity-glass-high), var(--opacity-glass-mid)); box-shadow: 0 4px 12px var(--shadow-auxiliary); transform: translateY(-2px); }
.level-item.locked { background: linear-gradient(135deg, var(--bg-locked), var(--bg-locked-secondary)); color: var(--color-text-locked); border-color: var(--border-locked); }
.level-item.locked:hover { transform: none; box-shadow: none; }
.level-item.completed { background: linear-gradient(135deg, var(--bg-completed), var(--bg-completed-secondary)); border-left: 5px solid var(--color-completed); box-shadow: 0 2px 8px var(--shadow-auxiliary-weak); }
.level-item.completed .level-status { color: var(--color-completed); font-weight: bold; text-shadow: 0 0 6px var(--shadow-accent); /* NEW: 完成状态光晕 */ }
.level-main-area { display: flex; align-items: center; flex-grow: 1; cursor: pointer; }
.level-item.locked .level-main-area { cursor: not-allowed; }
.level-avatar { width: 50px; height: 50px; border-radius: 5px; margin-right: 15px; border: 2px solid var(--border-auxiliary-strong); }
.level-item.locked .level-avatar {border-color: var(--border-locked); opacity: 0.8; }
.level-item.completed .level-avatar { border-color: var(--border-accent-strongest); }
.level-info { flex-grow: 1; }
.level-title { font-weight: bold; font-size: 1.05rem; color: var(--color-text-primary); margin-bottom: 0.5rem;}
.level-item.locked .level-title { color: var(--color-text-locked); }
.level-difficulty { color: var(--color-auxiliary-primary); }
.level-item.locked .level-difficulty { color: var(--color-text-muted); }
.level-status-area { display: flex; flex-direction: column; align-items: flex-end; gap: 5px; }
.level-status { font-weight: bold; color: var(--color-unlocked); }
.level-item.locked .level-status { color: var(--color-locked); }
.feedback-button { padding: 4px 8px; font-size: 0.7rem; background: linear-gradient(135deg, var(--color-auxiliary-primary), var(--color-bg-tertiary)); color: white; border: none; border-radius: 10px; cursor: pointer; }
.feedback-button:hover { background: linear-gradient(135deg, var(--color-auxiliary-light), var(--color-auxiliary-primary)); }

/* --- 3 & 5. Chat View --- */
.chat-view { 
  /* 使用半透明渐变，让底下的粒子背景透出来 */
  background: linear-gradient(135deg, rgba(17, 48, 99, 0.35), rgba(76, 91, 136, 0.35), rgba(35, 94, 140, 0.35));
  /* 增加毛玻璃效果，让背景粒子模糊，突出聊天内容 */
  backdrop-filter: blur(2px);
}
.chat-history { flex-grow: 1; overflow-y: auto; padding: 15px; display: flex; flex-direction: column; gap: 15px; }
.message-row { display: flex; align-items: flex-start; gap: 10px; max-width: 92%; }
.chat-avatar { width: 40px; height: 40px; background: linear-gradient(135deg, var(--color-bg-tertiary), var(--color-bg-secondary)); border-radius: 50%; flex-shrink: 0; cursor: pointer; border: 2px solid var(--border-auxiliary-strong); transition: transform 0.2s ease; }
.chat-avatar:hover { transform: scale(1.1); box-shadow: 0 2px 8px var(--shadow-auxiliary-strong); }
.message-bubble { background: linear-gradient(135deg, rgba(255, 255, 255, 0.10), rgba(255, 255, 255, 0.06)); padding: 8px 10px; border-radius: 18px; word-break: break-word; color: var(--color-text-primary); backdrop-filter: blur(8px); border: 1px solid var(--border-white); text-align: justify; }
.message-row.player { align-self: flex-end; flex-direction: row-reverse; }
.message-row.player .message-bubble { background: linear-gradient(135deg, rgba(221, 197, 126, 0.25), rgba(221, 197, 126, 0.18)); border-color: var(--border-accent-strong); color: #fff; }
.message-row.npc .message-bubble { border-top-left-radius: 0; }
.message-row.player .message-bubble { border-top-right-radius: 0; }
.chat-footer { display: flex; padding: 10px; background: linear-gradient(135deg, var(--color-bg-secondary), var(--color-bg-dark)); border-top: 2px solid var(--border-auxiliary); gap: 10px; align-items: center; }
.chat-footer .chat-textarea { flex-grow: 1; border: 1px solid var(--border-auxiliary-weak); border-radius: 10px; padding: 5px 10px; resize: none; overflow-y: auto; line-height: 1.4; font-family: inherit; font-size: inherit; outline: none; background: rgba(255, 255, 255, 0.95); color: var(--color-text-dark); min-height: 40px; }
.chat-footer .submit-button, .chat-footer .reset-button {padding: 11px 8px; min-width: 50px; align-self: center; flex-shrink: 0; background: linear-gradient(135deg, var(--color-accent-primary), var(--color-accent-secondary)); color: var(--color-text-dark); font-weight: bold; transition: all 0.3s ease; }/* New: Container for right-side buttons to stack them vertically */
.chat-actions-right { display: flex; flex-direction: column; gap: 4px; align-items: center; }
.chat-footer .send-button { width: 40px; height: 40px; border-radius: 50%; font-size: 1.2rem; font-weight: bold; flex-shrink: 0; background: linear-gradient(135deg, var(--color-accent-primary), var(--color-accent-secondary)); color: var(--color-text-dark); border: none; display: flex; justify-content: center; align-items: center; }
.mic-button { width: 40px; height: 40px; border-radius: 50%; font-size: 1.2rem; background: linear-gradient(135deg, var(--opacity-glass-high), var(--opacity-glass-mid)); border: 1px solid var(--border-auxiliary); display: flex; justify-content: center; align-items: center; cursor: pointer; flex-shrink: 0; color: var(--color-accent-primary); }
.mic-button.recording { background: linear-gradient(135deg, var(--color-error), var(--color-recording)); color: white; border-color: var(--color-recording); }

/* --- Modals --- */
.modal-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background-color: var(--bg-overlay-dark); display: flex; justify-content: center; align-items: center; z-index: 100; backdrop-filter: blur(4px); }
.feedback-modal, .info-modal, .profile-modal, .user-id-modal, .loading-modal, .memento-modal { background: linear-gradient(135deg, var(--color-bg-secondary), var(--color-bg-primary)); padding: 20px; border-radius: 10px; width: 85%; max-width: 400px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 10px; border: 2px solid var(--border-accent-stronger); box-shadow: 0 8px 32px var(--shadow-darkest); color: var(--color-text-primary); }
.feedback-image { width: 80px; height: 80px; background: linear-gradient(135deg, var(--color-bg-tertiary), var(--color-bg-secondary)); display: flex; justify-content: center; align-items: center; color: var(--color-accent-primary); margin-bottom: 10px; border-radius: 8px; border: 2px solid var(--border-accent-stronger); }
.feedback-modal p, .info-modal p, .profile-modal p { margin: 2px 0; text-align: left; }
.try-again-text { font-weight: bold; margin-top: 10px !important; text-align: center; color: var(--color-accent-primary); }
.feedback-modal button, .info-modal button, .profile-modal button, .user-id-modal button, .memento-modal button { margin-top: 15px; width: 100px; background: linear-gradient(135deg, var(--color-accent-primary), var(--color-accent-secondary)); color: var(--color-text-dark); font-weight: bold; border: none; }
.info-modal p { text-align: left; }
.profile-avatar { width: 260px; height: 260px; background: linear-gradient(135deg, var(--color-bg-tertiary), var(--color-bg-secondary)); margin-bottom: 10px; border: 3px solid var(--border-accent-stronger); border-radius: 8px; cursor: pointer;}

/* --- Loading Modal & Animation --- */
.loading-modal { justify-content: center; align-items: center; gap: 20px; }
.loading-spinner { width: 40px; height: 40px; border: 4px solid rgba(221, 197, 126, 0.2); border-top: 4px solid var(--color-accent-primary); border-radius: 50%; animation: spin 1s linear infinite; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

/* --- New User ID Modal Styles --- */
.user-id-modal input { width: 100%; padding: 10px; border: 1px solid var(--border-auxiliary); border-radius: 5px; margin-top: 5px; background: rgba(255, 255, 255, 0.95); color: var(--color-text-dark); }
.user-id-modal .modal-subtitle { font-size: 0.9rem; color: var(--color-auxiliary-primary); }
.error-text { color: var(--color-error); font-size: 0.9rem; height: 1.2em; font-weight: bold; }

/* --- Bottom Navigation & Me Page --- */
.bottom-nav { display: flex; border-top: 2px solid var(--border-auxiliary); background: linear-gradient(135deg, var(--color-bg-secondary), var(--color-bg-dark)); }
.bottom-nav button { flex-grow: 1; padding: 15px 0; border: none; background: none; font-size: 1rem; color: var(--color-text-secondary); transition: all 0.3s ease; }
.bottom-nav button.active { color: var(--color-accent-primary); font-weight: bold; background: linear-gradient(135deg, var(--bg-completed), var(--bg-completed-secondary)); text-shadow: 0 0 8px var(--shadow-accent); /* NEW: 激活状态光晕 */ }
.me-page-content { padding: 20px; text-align: left; color: var(--color-text-primary); overflow-y: auto; }

/* --- NEW: Player Dashboard Styles --- */
.player-dashboard {
  display: flex;
  gap: 20px;
  padding: 15px;
  background: linear-gradient(135deg, var(--opacity-glass-mid), var(--opacity-glass-low));
  border-radius: 8px;
  margin-bottom: 20px;
  border: 1px solid var(--border-auxiliary);
  backdrop-filter: blur(8px);
}
.dashboard-picture-container {
  flex-shrink: 0;
}
.dashboard-picture {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border: 2px solid var(--border-accent-strongest);
  border-radius: 8px;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.dashboard-picture:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 16px var(--shadow-accent-stronger);
}
.dashboard-info {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.info-item {
  margin-bottom: 8px;
  font-size: 0.9rem;
  color: var(--color-text-primary);
}
.progress-section {
  margin-top: 8px;
}
.progress-bar-container {
  width: 100%;
  height: 12px;
  background: linear-gradient(135deg, var(--color-bg-dark), var(--color-bg-darker));
  border-radius: 6px;
  overflow: hidden;
  margin-top: 4px;
  border: 1px solid var(--border-auxiliary-weak);
}
.progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-accent-secondary), var(--color-accent-primary));
  border-radius: 6px;
  transition: width 0.5s ease-in-out;
  box-shadow: 0 0 8px var(--shadow-accent-stronger);
}

/* --- NEW: Me Page Memento Shelf --- */
.shelf-title { text-align: center; margin-top: 30px; margin-bottom: 15px; color: var(--color-accent-primary); font-size: 1.3rem; font-weight: bold; text-shadow: 0 0 8px var(--shadow-accent); /* NEW: 增加标题光晕感 */ }
.memento-shelf { display: grid; grid-template-columns: repeat(auto-fill, minmax(80px, 1fr)); gap: 15px; padding: 10px; background: linear-gradient(135deg, var(--color-bg-secondary), var(--color-bg-dark)); border-radius: 8px; border: 1px solid var(--border-auxiliary); }
.memento-item { aspect-ratio: 1 / 1; border: 1px solid var(--border-auxiliary); border-radius: 8px; display: flex; justify-content: center; align-items: center; background: linear-gradient(135deg, rgba(255,255,255,0.06), var(--opacity-glass-ultra-low)); cursor: pointer; transition: transform 0.2s, box-shadow 0.2s; }
.memento-item:hover { transform: scale(1.05); box-shadow: 0 4px 12px var(--shadow-accent); }
.memento-item.locked { background: linear-gradient(135deg, var(--color-bg-dark), var(--color-bg-darker)); cursor: not-allowed; border-color: var(--border-locked); }
.memento-item.locked:hover { transform: none; box-shadow: none; }
.locked-icon { font-size: 2.5rem; color: var(--color-text-muted); font-weight: bold; }
.memento-icon { width: 80%; height: 80%; object-fit: contain; }

/* --- NEW: Assessment Button --- */
.assessment-button {
  display: block;
  margin: 30px auto 0;
  padding: 12px 25px;
  font-size: 1.1rem;
  font-weight: bold;
  background: linear-gradient(135deg, var(--color-accent-primary), var(--color-accent-secondary));
  color: var(--color-text-dark);
  border: none;
  border-radius: 8px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px var(--shadow-accent);
}
.assessment-button:hover {
  background: linear-gradient(135deg, var(--color-accent-light), var(--color-accent-primary));
  transform: translateY(-2px);
  box-shadow: 0 6px 16px var(--shadow-accent-strong);
}

/* --- NEW: Memento Award & Detail Modal --- */
.memento-title { font-size: 1.1rem; color: var(--color-text-extra); }
.memento-title-sub { font-size: 1.3rem; margin-top: -8px; color: var(--color-accent-primary); font-weight: bold; text-shadow: 0 0 8px var(--shadow-accent); /* NEW: 增加标题光晕感 */ }
.memento-image-large { 
  width: 200px;
  height: 200px;
  margin: 15px 0; 
  object-fit: contain; 
  background: linear-gradient(135deg, var(--color-bg-tertiary), var(--color-bg-secondary)); 
  padding: 10px; 
  border-radius: 8px;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  border: 2px solid var(--border-accent-stronger);
}
.memento-image-large:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 20px var(--shadow-accent-strong);
}
.memento-name { font-weight: bold; font-size: 1.2rem; color: var(--color-accent-primary); }
.memento-description { font-style: italic; color: var(--color-text-extra); font-size: 0.9rem; line-height: 1.5; }

/* --- NEW: Assessment Modal Image --- */
.assessment-image {
  width: 100%;
  max-width: 250px;
  height: auto;
  margin: 15px 0;
  border-radius: 8px;
  background: linear-gradient(135deg, var(--color-bg-tertiary), var(--color-bg-secondary));
  border: 2px solid var(--border-accent-stronger);
  cursor: pointer;
  box-shadow: 0 6px 20px var(--shadow-accent-strong);
}

/* --- Modal Scrollbars & Text Wrapping --- */
.feedback-modal, .info-modal, .memento-modal { max-height: 90vh; overflow-y: auto; }
.feedback-modal::-webkit-scrollbar, .info-modal::-webkit-scrollbar, .memento-modal::-webkit-scrollbar { width: 6px; }
.feedback-modal::-webkit-scrollbar-track, .info-modal::-webkit-scrollbar-track, .memento-modal::-webkit-scrollbar-track { background: var(--color-bg-dark); border-radius: 3px; }
.feedback-modal::-webkit-scrollbar-thumb, .info-modal::-webkit-scrollbar-thumb, .memento-modal::-webkit-scrollbar-thumb { background: var(--border-accent-strongest); border-radius: 3px; }
.feedback-modal::-webkit-scrollbar-thumb:hover, .info-modal::-webkit-scrollbar-thumb:hover, .memento-modal::-webkit-scrollbar-thumb:hover { background: var(--color-accent-secondary); }
.info-modal p, .profile-modal p, .feedback-modal p { white-space: pre-line; }

/* =============================================================== */
/* NEW: Justify Long Text for Better Readability                   */
/* =============================================================== */
.intro-content p,
.info-modal p,
.profile-modal p,
.feedback-modal p,
.memento-description {
  text-align: justify;
}

/* --- NEW: Image Viewer Modal --- */
.image-viewer-overlay {
  z-index: 110;
  background-color: var(--bg-overlay-darker);
  cursor: pointer;
}
.image-viewer-content {
  max-width: 90vw;
  max-height: 90vh;
  object-fit: contain;
  border-radius: 8px;
  box-shadow: 0 10px 30px var(--shadow-accent-stronger);
  cursor: default;
  border: 3px solid var(--border-accent-strongest);
}

/* --- Here are for the images--- */
.start-page-picture img {width: 100%;height: 100%;object-fit: cover; /* 或 contain，根据图片内容决定 */border-radius: 6px; /* 匹配容器的圆角 */}
.chat-avatar {
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  border-radius: 50%;
  background-clip: padding-box;
}
.profile-avatar {
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  border-radius: 10px;
  background-clip: padding-box;
}
/* --- Level List SVG Icon Styling --- */
.level-avatar {
  /* 确保SVG图标在div内居中 */
  display: flex;
  justify-content: center;
  align-items: center;
}
/* 设置SVG图标的基础大小和颜色 */
.level-avatar .icon-svg {
  width: 70%;  /* 让图标比容器稍小一点，留出边距 */
  height: 70%;
  color: var(--color-unlocked); /* 默认是“已解锁”的颜色 */
  transition: color 0.3s ease;
}
.level-item.locked .level-avatar .icon-svg {
  color: var(--color-locked);
}
.level-item.completed .level-avatar .icon-svg {
  color: var(--color-completed);
}
/* Style for the SVG icon itself */
.feedback-svg-icon {
  width: 60px;  /* Make the icon slightly smaller than its container */
  height: 60px;
}

/* Style for header icon buttons like help, etc. */
.header-icon-button {
  background: none;
  border: none;
  padding: 0;
  color: var(--color-accent-primary);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  margin-right: 1.5px;
  margin-bottom: -1.5px;
}

.mic-button.preparing {
  background-color: #f59e0b; /* 黄色，表示等待/警告 */
  border-color: #d97706;
  cursor: wait;
  animation: pulse-yellow 1s infinite;
}
.loading-dots {
  font-weight: bold;
  font-size: 20px;
  line-height: 10px;
  color: white;
}
@keyframes pulse-yellow {
  0% { transform: scale(1); }
  50% { transform: scale(1.05); }
  100% { transform: scale(1); }
}

.submit-button, 
.reset-button {
  /* 关键：允许识别文本中的 \n 进行换行 */
  white-space: pre-line; 
  /* 调整行高，防止两行文字隔得太远 */
  line-height: 1.15; 
  /* 确保文字居中 */
  text-align: center;
  /* 适当减小内边距，因为高度增加了，宽度可以窄一点 */
  padding: 4px 12px; 
  /* 稍微调小一点字号，防止双行太高撑破布局 */
  font-size: 13px; 
  /* 确保高度自适应，不要写死 height */
  height: auto;
  min-height: 40px; 
  /* 垂直居中内容 */
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

/* 定义锁定状态的样式 */
.submit-button.locked {
  background: #6b7280 !important;  /* 强制灰色背景 */
  border-color: #4b5563 !important;      /* 强制灰色边框 */
  color: #f3f4f6 !important;             /* 强制灰白文字 */
  cursor: not-allowed;
  opacity: 1; 
  box-shadow: none !important; /* 去掉原本可能存在的阴影/光晕 */
}

/* 导师聊天重点内容加粗样式 */
.message-bubble strong {
  /* 使用您设计系统中的亮色强调色，使其更醒目 */
  color: #e4d08f; 
  /* 可以稍微增加字重，使其更突出 */
  font-weight: 500;
}

</style>

