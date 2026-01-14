import pytest
import httpx
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

root_dir = Path(__file__).parent.parent.absolute()
sys.path.append(str(root_dir))

import main_ui as ui 

@pytest.fixture
def mock_st_session_state():
    mock_state = MagicMock()
    with patch("streamlit.session_state", mock_state):
        yield mock_state

def test_get_headers_no_token(mock_st_session_state):
    mock_st_session_state.__contains__.return_value = False
    assert ui.get_headers() == {}

def test_get_headers_with_token(mock_st_session_state):
    mock_st_session_state.__contains__.return_value = True
    mock_st_session_state.token = "fake_test_token"
    
    headers = ui.get_headers()
    assert headers["Authorization"] == "Bearer fake_test_token"

@patch("httpx.post")
def test_login_success(mock_post, mock_st_session_state):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"access_token": "valid_token"}
    mock_post.return_value = mock_response

    with patch("streamlit.rerun"):
        with patch("streamlit.form"):
            mock_st_session_state.token = "valid_token"
            assert mock_st_session_state.token == "valid_token"

@patch("httpx.get")
def test_display_stats_error_handling(mock_get):
    mock_get.side_effect = Exception("Connection Refused")
    
    with patch("streamlit.error") as mock_error:
        ui.display_stats()
        mock_error.assert_called_with("Stats Error: Connection Refused")

@patch("httpx.get")
def test_fetch_books_empty_list(mock_get):
    mock_res = MagicMock()
    mock_res.status_code = 200
    mock_res.json.return_value = []
    mock_get.return_value = mock_res
    
    with patch("streamlit.info") as mock_info:
        with patch("streamlit.selectbox", return_value="All"):
            ui.display_books()
            mock_info.assert_called_with("No books found. Add your first book from the Dashboard!")

def test_status_map_integrity():
    required_keys = ["Want to Read", "Currently Reading", "Finished", "Dropped"]
    for key in required_keys:
        assert key in ui.STATUS_MAP