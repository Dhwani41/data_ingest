import fitz  # PyMuPDF
import base64
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import PydanticOutputParser
from typing import List
from models import ProductSchema
from pydantic import BaseModel

# Wrapper for list of products
class ProductList(BaseModel):
    products: List[ProductSchema]

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# ... existing imports ...

def extract_products_from_pdf(pdf_path: str, api_key: str) -> List[ProductSchema]:
    # ... existing initialization ...
    llm = ChatGoogleGenerativeAI(
        temperature=0, 
        model="gemini-2.5-flash-lite", 
        google_api_key=api_key,
        extra_body={"media_resolution": "high"}
    )
    
    parser = PydanticOutputParser(pydantic_object=ProductList)
    all_products = []

    doc = fitz.open(pdf_path)
    
    # Define retry policy: wait 2^x * 1 second between retries, up to 5 attempts
    @retry(
        wait=wait_exponential(multiplier=1, min=4, max=60),
        stop=stop_after_attempt(5),
        retry=retry_if_exception_type(Exception) # Retrying all exceptions for simplicity, but ideally target 429s
    )
    def process_page_with_retry(page_num, message):
        response = llm.invoke([message])
        return response

    # Iterate through pages
    for page_num in range(len(doc)):
        try:
             # ... existing image conversion ...
            page = doc.load_page(page_num)
            # Set higher DPI for better OCR
            pix = page.get_pixmap(dpi=300)
            img_data = pix.tobytes("png")
            img_base64 = base64.b64encode(img_data).decode("utf-8")
            
            # Create message with image
            message = HumanMessage(
                content=[
                    {
                        "type": "text", 
                        "text": "You are a meticulous data extraction specialist. Your goal is to extract a list of product objects from the provided catalog image.\n\n"
                                "EXTRACTION STRATEGY:\n"
                                "1. **Identify the SKU first**: Every item is defined by a unique code (e.g., 'ARC-87681K').\n"
                                "2. **Find the Name**: The specific name for THAT SKU is usually the text directly ABOVE or BELOW the SKU. Do not reuse a name from a previous SKU if the text has changed.\n"
                                "3. **Locate the Price**: Look for 'Rs.' followed by a number near the SKU. It MUST be the price for that specific item.\n"
                                "4. **Ignore Headers**: Do not extract section titles (e.g., 'Kubix Prime') as product names.\n\n"
                                "CRITICAL CONSTRAINTS:\n"
                                "- If a name mentions '2-way' and the next item mentions '3-way', ensure the JSON reflects this difference exactly as written.\n"
                                "- If you see multiple SKUs in a group, create a separate JSON object for EVERY SINGLE SKU.\n"
                                "- Output ONLY a valid JSON list of products.\n\n" + parser.get_format_instructions()
                    },
                    {
                        "type": "image_url", 
                        "image_url": {"url": f"data:image/png;base64,{img_base64}"}
                    }
                ]
            )
            
            # Invoke LLM with retry
            try:
                response = process_page_with_retry(page_num, message)
            except Exception as e:
                print(f"Failed to process page {page_num + 1} after retries: {e}")
                continue
            
            # Parse output
            try:
                content = response.content
                # ... existing parsing logic ...
                # Clean up markdown code blocks if present
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                try:
                    parsed_result = parser.parse(content)
                except Exception:
                    # Fallback to ast.literal_eval for Python-like lists (single quotes)
                    import ast
                    data = ast.literal_eval(content)
                    if isinstance(data, list):
                        parsed_result = ProductList(products=[ProductSchema(**item) for item in data])
                    elif isinstance(data, dict):
                         # If it returns a dict with 'products' key or just a single product dict (unlikely based on prompt but possible)
                         if 'products' in data:
                             parsed_result = ProductList(products=[ProductSchema(**item) for item in data['products']])
                         else:
                             # Try to treat as single product? Or just list of one?
                             parsed_result = ProductList(products=[ProductSchema(**data)])
                    else:
                        raise ValueError("Unexpected data format")

                all_products.extend(parsed_result.products)
            except Exception as e:
                print(f"Error parsing page {page_num + 1}: {e}")
                print(f"Raw response (truncated): {response.content[:500]}...")
                
        except Exception as e:
            print(f"Error processing page {page_num + 1}: {e}")

    doc.close()
    return all_products
