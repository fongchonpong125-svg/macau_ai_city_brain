"""AI 串流輸出視覺面板 — DeepSeek stream=True 串流顯示。"""
import streamlit as st

from services.deepseek_service import generate_city_analysis_stream


def stream_analysis(
    city_status: dict,
    task_type: str,
    button_label: str = "啟動 DeepSeek AI 分析",
    key: str = "ai",
) -> None:
    """渲染 AI 分析面板：按鈕觸發 → 串流輸出 → 完成提示。"""
    st.markdown('<div class="section-title">🤖 AI 城市判斷</div>', unsafe_allow_html=True)

    if st.button(button_label, type="primary", use_container_width=True, key=key):
        with st.status("正在整合澳門即時數據並生成 AI 決策報告……", expanded=True) as status:
            full_response = ""
            placeholder = st.empty()

            for chunk in generate_city_analysis_stream(city_status, task_type):
                full_response += chunk
                placeholder.markdown(
                    f'<div class="ai-panel"><div class="ai-label">AI 分析輸出</div>{full_response}</div>',
                    unsafe_allow_html=True,
                )

            status.update(label="✅ AI 決策報告生成完成", state="complete", expanded=True)


def stream_analysis_inline(
    city_status: dict,
    task_type: str,
    expanded: bool = True,
) -> None:
    """不帶按鈕的內聯串流分析（用於自動加載場景）。"""
    full_response = ""
    placeholder = st.empty()

    for chunk in generate_city_analysis_stream(city_status, task_type):
        full_response += chunk
        placeholder.markdown(
            f'<div class="ai-panel"><div class="ai-label">AI 分析輸出</div>{full_response}</div>',
            unsafe_allow_html=True,
        )
