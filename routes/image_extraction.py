"""
Image Ingredient Extraction Route
Extracts ingredient list from product images using Groq Vision API
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from groq import Groq
import base64
import os
from typing import List, Dict
import json
from services.llm.analysis_pipeline import run_ingredient_analysis
from utils.jwt_auth import get_current_user


router = APIRouter(prefix="/api/image", tags=["image"])

# Groq client
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Supported image formats
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def is_allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def encode_image_to_base64(image_bytes: bytes) -> str:
    """Convert image bytes to base64 string"""
    return base64.b64encode(image_bytes).decode('utf-8')


async def extract_ingredients_from_image(image_base64: str, mime_type: str) -> Dict:
    """
    Use Groq Vision API to extract ingredients from product image
    
    Args:
        image_base64: Base64 encoded image
        mime_type: Image MIME type (image/jpeg, image/png, etc.)
    
    Returns:
        Dict with extracted ingredients and metadata
    """
    
    prompt = """
You are an expert at reading food product labels and extracting ingredient lists.

Analyze this image and extract the ingredient list from the product label.

**Instructions:**
1. Look for the "Ingredients:" or "Contains:" section on the label
2. Extract ALL ingredients in the exact order they appear
3. Return ONLY a JSON object with this structure:

{
  "ingredients": ["ingredient1", "ingredient2", "ingredient3"],
  "product_name": "Product name if visible",
  "found": true/false
}

**Important:**
- If you can clearly see ingredients, set "found": true
- If no ingredients are visible or readable, set "found": false
- Each ingredient should be a separate item in the array
- Remove any allergen warnings or nutritional info - ONLY ingredients
- Keep ingredient names as they appear on the label
- If ingredients contain sub-ingredients in parentheses, keep them together

**Example:**
If label says: "Ingredients: Wheat Flour, Sugar, Palm Oil (RSPO Certified), Salt"
Return:
{
  "ingredients": ["Wheat Flour", "Sugar", "Palm Oil (RSPO Certified)", "Salt"],
  "product_name": "Chocolate Cookies",
  "found": true
}

Now analyze the image and return ONLY the JSON object, nothing else.
"""
    
    try:
        completion = groq_client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.1, 
            max_tokens=1000,
        )
        
        # Extract response
        response_text = completion.choices[0].message.content.strip()
        
        # Parse JSON response
        if response_text.startswith("```json"):
            response_text = response_text.replace("```json", "").replace("```", "").strip()
        elif response_text.startswith("```"):
            response_text = response_text.replace("```", "").strip()
        
        # Parse JSON
        result = json.loads(response_text)
        
        return {
            "success": True,
            "data": result,
            "raw_response": response_text
        }
        
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "error": "Failed to parse ingredients from response",
            "raw_response": response_text,
            "details": str(e)
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error calling Groq API: {str(e)}",
            "details": str(e)
        }


@router.post("/extract-ingredients")
async def extract_ingredients(file: UploadFile = File(...)):
    """
    Extract ingredients from product image
    
    **Request:**
    - file: Image file (PNG, JPG, JPEG, WEBP) - max 10MB
    
    **Response:**
    ```json
    {
      "success": true,
      "ingredients": ["ingredient1", "ingredient2"],
      "product_name": "Product Name",
      "found": true,
      "message": "Successfully extracted 5 ingredients"
    }
    ```
    """
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    if not is_allowed_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Read file
    try:
        image_bytes = await file.read()
        
        # Check file size
        if len(image_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024)}MB"
            )
        
        # Get MIME type
        extension = file.filename.rsplit('.', 1)[1].lower()
        mime_type = f"image/{extension}" if extension != 'jpg' else "image/jpeg"
        
        # Encode to base64
        image_base64 = encode_image_to_base64(image_bytes)
        
        # Extract ingredients using Groq Vision
        result = await extract_ingredients_from_image(image_base64, mime_type)
        
        if not result["success"]:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": result.get("error", "Failed to extract ingredients"),
                    "details": result.get("details", "Unknown error")
                }
            )
        
        # Extract data
        data = result["data"]
        ingredients = data.get("ingredients", [])
        product_name = data.get("product_name", "Unknown Product")
        found = data.get("found", False)
        
        if not found:
            return JSONResponse(
                status_code=200,
                content={
                    "success": False,
                    "found": False,
                    "message": "No ingredients found in the image. Please ensure the ingredient list is clearly visible.",
                    "ingredients": [],
                    "product_name": None
                }
            )
        
        # Success response
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "found": True,
                "ingredients": ingredients,
                "product_name": product_name,
                "ingredient_count": len(ingredients),
                "message": f"Successfully extracted {len(ingredients)} ingredients from {product_name}",
                "raw_response": result.get("raw_response", "")  # For debugging
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing image: {str(e)}"
        )


@router.post("/test-extraction")
async def test_extraction(file: UploadFile = File(...)):
    """
    Test endpoint - returns raw Groq response for debugging
    """
    try:
        image_bytes = await file.read()
        extension = file.filename.rsplit('.', 1)[1].lower()
        mime_type = f"image/{extension}" if extension != 'jpg' else "image/jpeg"
        image_base64 = encode_image_to_base64(image_bytes)
        
        result = await extract_ingredients_from_image(image_base64, mime_type)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": result["success"],
                "raw_response": result.get("raw_response", ""),
                "parsed_data": result.get("data", {}),
                "error": result.get("error", None)
            }
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )


# Health check endpoint
@router.get("/health")
async def health_check():
    """Check if image extraction service is working"""
    return {
        "status": "healthy",
        "service": "image-ingredient-extraction",
        "model": "llama-3.2-90b-vision-preview",
        "max_file_size": f"{MAX_FILE_SIZE / (1024*1024)}MB",
        "allowed_formats": list(ALLOWED_EXTENSIONS)
    }





@router.post("/extract-and-chat")
async def extract_image_and_chat(
    file: UploadFile = File(...),
    user_message: str | None = None,
    user=Depends(get_current_user)
):
    """
    Image → Ingredients → Chat Analysis
    """

    image_bytes = await file.read()
    extension = file.filename.rsplit('.', 1)[1].lower()
    mime_type = f"image/{extension}" if extension != 'jpg' else "image/jpeg"
    image_base64 = encode_image_to_base64(image_bytes)

    result = await extract_ingredients_from_image(image_base64, mime_type)

    if not result["success"]:
        raise HTTPException(status_code=500, detail="Image extraction failed")

    data = result["data"]
    ingredients = data.get("ingredients", [])
    found = data.get("found", False)

    if not found or not ingredients:
        return {
            "success": False,
            "message": "Ingredients not available from image"
        }

    normalized_message = (
        user_message.strip()
        if user_message and user_message.strip()
        else "General health and daily consumption"
    )


    analysis = run_ingredient_analysis(
        ingredients=ingredients,
        user_context=normalized_message
    )


    return {
        "success": True,
        "ingredients": ingredients,
        "response": analysis["plain_language_output"]
    }
