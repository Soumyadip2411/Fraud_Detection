# Fraud Detection ML App

A Streamlit-based web application for detecting fraudulent online transactions using machine learning.

## Features

- Interactive web interface for fraud prediction
- Pre-trained ML model for real-time predictions
- Docker containerization for easy deployment
- Optimized for Vercel deployment

## Project Structure

```
fraud-prediction/
├── project.py                     # Main Streamlit application
├── fraud_detection_pipeline.pkl   # Pre-trained ML model
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Docker configuration
├── docker-compose.yml            # Docker Compose for local testing
├── vercel.json                   # Vercel deployment configuration
├── .dockerignore                 # Docker ignore file
└── README.md                     # This file
```

## Local Development

### Using Docker Compose (Recommended)

1. Make sure Docker and Docker Compose are installed
2. Run the application:
   ```bash
   docker-compose up --build
   ```
3. Open your browser and go to `http://localhost:8501`

### Using Docker directly

1. Build the Docker image:
   ```bash
   docker build -t fraud-detection-app .
   ```

2. Run the container:
   ```bash
   docker run -p 8501:8501 fraud-detection-app
   ```

### Using Python directly

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   streamlit run project.py
   ```

## Deployment to Vercel

### Prerequisites

1. Vercel account (free tier available)
2. Vercel CLI installed (`npm i -g vercel`)
3. Git repository (GitHub, GitLab, or Bitbucket)

### Deployment Steps

1. **Push your code to a Git repository:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

2. **Deploy using Vercel CLI:**
   ```bash
   vercel login
   vercel --prod
   ```

3. **Or deploy via Vercel Dashboard:**
   - Go to [vercel.com](https://vercel.com)
   - Click "New Project"
   - Import your Git repository
   - Vercel will automatically detect the Dockerfile and deploy

### Important Notes for Vercel Deployment

- **Model File Size**: Ensure your `fraud_detection_pipeline.pkl` file is not too large. Vercel has file size limits.
- **Memory Limits**: Vercel has memory constraints for serverless functions.
- **Cold Starts**: First requests might be slower due to container initialization.

## Configuration

### Environment Variables

The following environment variables can be configured:

- `STREAMLIT_SERVER_PORT`: Port for the Streamlit server (default: 8501)
- `STREAMLIT_SERVER_ADDRESS`: Server address (default: 0.0.0.0)
- `STREAMLIT_SERVER_HEADLESS`: Run in headless mode (default: true)
- `STREAMLIT_BROWSER_GATHER_USAGE_STATS`: Disable usage statistics (default: false)

## Troubleshooting

### Common Issues

1. **Model file not found**: Ensure `fraud_detection_pipeline.pkl` is in the same directory as `project.py`

2. **Port conflicts**: If port 8501 is already in use, modify the port in docker-compose.yml or Dockerfile

3. **Memory issues**: If the model is too large, consider:
   - Compressing the model file
   - Using a smaller model
   - Deploying to a platform with higher memory limits

4. **Slow predictions**: This is normal for ML models. Consider optimizing the model or using a faster prediction method.

## Performance Optimization

- The Docker image is optimized for size and speed
- Model loading is done once at startup
- Streamlit caching can be added for repeated predictions
- Consider using model quantization for faster inference

## Security Considerations

- The app is configured to run in headless mode
- Usage statistics are disabled
- Consider adding authentication if deploying publicly

## Support

For issues or questions, please check the troubleshooting section or create an issue in the repository.
