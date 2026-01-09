// 后端 API 地址 (注意末尾的斜杠，根据 FastAPI 的 trailing_slash 行为调整)
const API_URL = "http://localhost:8000/api/v1/tasks/";

// 创建右键菜单
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "save-selection",
    title: "Save selection to Knowledge Base",
    contexts: ["selection"]
  });
});

// 处理图标点击事件 (保存整页)
chrome.action.onClicked.addListener((tab) => {
  if (tab.url.startsWith("http")) {
    chrome.scripting.executeScript({
      target: { tabId: tab.id },
      function: getPageContent
    }, (results) => {
      if (results && results[0]) {
        const data = results[0].result;
        sendToAPI(data.url, data.title, data.content, "plugin", tab.id);
      }
    });
  }
});

// 处理右键菜单点击
chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === "save-selection") {
    sendToAPI(tab.url, tab.title, info.selectionText, "plugin", tab.id);
  }
});

// 注入页面的函数 (获取 Readability 解析后的内容 - 这里简化为 innerText)
// 注意：在生产环境中，这里应该注入 Readability.js 库
function getPageContent() {
  return {
    url: window.location.href,
    title: document.title,
    content: document.body.innerText // 简化版，实际可用 Readability
  };
}

// 发送数据到后端
function sendToAPI(url, title, content, source, tabId) {
  fetch(API_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      url: url,
      title: title,
      content: content,
      source: source
    })
  })
  .then(response => {
    if (response.ok) {
      // 成功通知
      if (tabId) {
        chrome.scripting.executeScript({
          target: { tabId: tabId },
          func: () => alert("✅ 已保存到知识库!")
        }).catch(err => console.log("Notification failed:", err));
      }
    } else {
      console.error("Failed to save", response);
      if (tabId) {
        chrome.scripting.executeScript({
          target: { tabId: tabId },
          func: () => alert("❌ 保存失败，请检查服务器连接")
        }).catch(err => console.log("Notification failed:", err));
      }
    }
  })
  .catch(error => {
    console.error("Error:", error);
    if (tabId) {
        chrome.scripting.executeScript({
          target: { tabId: tabId },
          func: () => alert("❌ 连接错误: 无法连接到服务器 (localhost:8000)")
        }).catch(err => console.log("Notification failed:", err));
    }
  });
}
