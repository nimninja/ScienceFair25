import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bootstrap  # noqa: F401

import streamlit as st
import time
import numpy as np
from pymongo_test_insert import collection_name
from pandas import DataFrame

st.set_page_config(
    page_title="Diagnosis Bot"
)
st.title(":grey[Diagnosis Bot]")


share_url = "https://sites.google.com/view/cardiosense-diagnosis-chatbot/home?pli=1"

html_code = f"""
<input type="text" value="{share_url}" id="shareLink" style="position:absolute; left:-9999px;" readonly>
<button onclick="copyLink()" style="padding:10px 16px; font-size:16px;">Share</button>

<script>
function copyLink() {{
  var copyText = document.getElementById("shareLink");
  copyText.style.display = 'block';  // ensure it's visible to select
  copyText.select();
  copyText.setSelectionRange(0, 99999); 
  document.execCommand("copy");
  document.getElementById("copiedMsg").style.display = "block";
  copyText.style.display = 'none';  // hide it again
}}
</script>
"""

st.components.v1.html(html_code, height=100)



html_code = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Coze Chatbot</title>
</head>
<body>
    <div id="coze-chat-container" style="width: 100%; height: 500px;"></div>
    <script src="https://sf-cdn.coze.com/obj/unpkg-va/flow-platform/chat-app-sdk/1.2.0-beta.5/libs/oversea/index.js"></script>
    <script>
        document.addEventListener("DOMContentLoaded", function () {
            const chatContainer = document.getElementById("coze-chat-container");
            if (chatContainer) {
                const chatClient = new CozeWebSDK.WebChatClient({
                    config: { bot_id: '7488837042885951494' },
                    componentProps: { title: 'Coze' },
                    auth: {
                        type: 'token',
                        token: '__COZE_TOKEN__',
                        onRefreshToken: function () { return '__COZE_TOKEN__'; }
                    }
                });
                chatClient.render(chatContainer);
            } else {
                console.error("Chat container not found!");
            }
        });
    </script>
</body>
</html>
"""
from paths import require_env
html_code = html_code.replace("__COZE_TOKEN__", require_env("COZE_API_TOKEN"))
st.components.v1.html(html_code, height=550)
import streamlit as st
import streamlit.components.v1 as components






st.sidebar.success("Select a page")

# Programmatically set the config to hide error details
st.set_option('client.showErrorDetails', False)








