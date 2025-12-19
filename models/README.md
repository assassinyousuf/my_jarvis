# Models Directory

This directory is for storing information about your LM Studio models.

## Current Model
- **Name**: Phi-3 Mini Q4_K_M
- **Size**: ~3-4B parameters
- **Format**: GGUF (quantized)
- **API Endpoint**: http://127.0.0.1:1234

## Setup Instructions

1. **Download a model in LM Studio**:
   - Open LM Studio
   - Go to the "Discover" tab
   - Search for "Phi-3 Mini" or similar 3-4B models
   - Download the Q4_K_M quantized version

2. **Start the Local API Server**:
   - In LM Studio, go to "Local Server" tab
   - Load your downloaded model
   - Click "Start Server"
   - Server should run on http://127.0.0.1:1234

3. **Test Connection**:
   ```python
   python agent.py
   ```

## Recommended Models for RTX 4050

- **Phi-3 Mini (3.8B)** - Fast, good for general tasks
- **Mistral 7B** - Better quality, slightly slower
- **TinyLlama (1.1B)** - Very fast, basic tasks

## Notes

- Quantized models (Q4_K_M, Q5_K_M) run faster with less VRAM
- You can switch models in LM Studio's Local Server tab
- Update `MODEL_NAME` in `agent.py` if you change models
