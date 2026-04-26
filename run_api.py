"""
run_api.py — Lance le serveur FastAPI du Keyce OpenAPI Generator
"""
import uvicorn
 
if __name__ == "__main__":
    print("=====================================")
    print(" Keyce OpenAPI Generator — API ")
    print("=====================================")
    print("Serveur démarré : http://127.0.0.1:8000")
    print("Documentation  : http://127.0.0.1:8000/docs")
    print("Arrêter        : Ctrl+C")
    print("=====================================")
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
