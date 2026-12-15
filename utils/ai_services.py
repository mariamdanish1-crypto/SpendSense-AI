import streamlit as st
import json
import tempfile
import os
from google import genai
from google.genai import types

MODEL_NAME = "gemini-3.8-flash"
