#!/usr/bin/env python3
"""
Celesta Glow Backend API Testing Script
Tests critical flows: niche separation, coupon flow, TBL blocking, customer admin, site settings
"""

import requests
import json
import sys
from datetime import datetime, timezone

# Configuration
BASE_URL = "https://ch1-graphics.preview.emergentagent.com/api"
ADMIN_TOKEN = "celestaglow2024"
HEADERS = {
    "X-Admin-Token": ADMIN_TOKEN,
    "Content-Type": "application/json"
}

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.results = []
    
    def add_result(self, test_name, passed, details=""):
        self.results.append({
            "test": test_name,
            "passed": passed,
            "details": details
        })
        if passed:
            self.passed += 1
        else:
            self.failed += 1
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
    
    def summary(self):
        print(f"\n{'='*60}")
        print(f"TEST SUMMARY: {self.passed} passed, {self.failed} failed")
        print(f"{'='*60}")
        
        if self.failed > 0:
            print("\nFAILED TESTS:")
            for result in self.results:
                if not result["passed"]:
                    print(f"❌ {result['test']}: {result['details']}")
        
        return self.failed == 0

def test_niche_separation(results):
    """Test 1: Niche separation - verify products/combos/concerns/categories filter strictly by niche"""
    print("\n🔍 Testing Niche Separation...")
    
    # Test products by niche
    niches = ["anti-aging", "skincare", "cosmetics"]
    
    for niche in niches:
        try:
            # Test products
            resp = requests.get(f"{BASE_URL}/products?niche={niche}")
            if resp.status_code == 200:
                products = resp.json()
                # Check that all products belong to the requested niche
                wrong_niche_products = [p for p in products if p.get("niche") != niche]
                if wrong_niche_products:
                    results.add_result(f"Products niche={niche} separation", False, 
                                     f"Found {len(wrong_niche_products)} products with wrong niche")
                else:
                    results.add_result(f"Products niche={niche} separation", True, 
                                     f"All {len(products)} products correctly filtered")
            else:
                results.add_result(f"Products niche={niche} separation", False, 
                                 f"HTTP {resp.status_code}: {resp.text}")
            
            # Test combos
            resp = requests.get(f"{BASE_URL}/combos?niche={niche}")
            if resp.status_code == 200:
                combos = resp.json()
                # Combos with no niche set are universal and should appear in all niches
                wrong_niche_combos = [c for c in combos if c.get("niche") and c.get("niche") != niche]
                if wrong_niche_combos:
                    results.add_result(f"Combos niche={niche} separation", False, 
                                     f"Found {len(wrong_niche_combos)} combos with wrong niche")
                else:
                    results.add_result(f"Combos niche={niche} separation", True, 
                                     f"All {len(combos)} combos correctly filtered")
            else:
                results.add_result(f"Combos niche={niche} separation", False, 
                                 f"HTTP {resp.status_code}: {resp.text}")
        except Exception as e:
            results.add_result(f"Niche {niche} separation", False, f"Exception: {str(e)}")
    
    # Test concerns - get a known concern and verify products
    try:
        resp = requests.get(f"{BASE_URL}/concerns")
        if resp.status_code == 200:
            concerns = resp.json()
            if concerns:
                concern_slug = concerns[0]["slug"]
                resp = requests.get(f"{BASE_URL}/concerns/{concern_slug}")
                if resp.status_code == 200:
                    data = resp.json()
                    products = data.get("products", [])
                    # Check that all products have this concern in their concerns array
                    wrong_concern_products = [p for p in products if concern_slug not in p.get("concerns", [])]
                    if wrong_concern_products:
                        results.add_result(f"Concern {concern_slug} product filtering", False, 
                                         f"Found {len(wrong_concern_products)} products without the concern")
                    else:
                        results.add_result(f"Concern {concern_slug} product filtering", True, 
                                         f"All {len(products)} products correctly have the concern")
                else:
                    results.add_result("Concern product filtering", False, f"HTTP {resp.status_code}")
            else:
                results.add_result("Concern product filtering", False, "No concerns found")
        else:
            results.add_result("Concern product filtering", False, f"HTTP {resp.status_code}")
    except Exception as e:
        results.add_result("Concern product filtering", False, f"Exception: {str(e)}")
    
    # Test categories - get a known category and verify products
    try:
        resp = requests.get(f"{BASE_URL}/categories")
        if resp.status_code == 200:
            categories = resp.json()
            if categories:
                category_slug = categories[0]["slug"]
                resp = requests.get(f"{BASE_URL}/categories/{category_slug}")
                if resp.status_code == 200:
                    data = resp.json()
                    products = data.get("products", [])
                    # Check that all products belong to this category
                    wrong_category_products = [p for p in products if p.get("category") != category_slug]
                    if wrong_category_products:
                        results.add_result(f"Category {category_slug} product filtering", False, 
                                         f"Found {len(wrong_category_products)} products with wrong category")
                    else:
                        results.add_result(f"Category {category_slug} product filtering", True, 
                                         f"All {len(products)} products correctly belong to category")
                else:
                    results.add_result("Category product filtering", False, f"HTTP {resp.status_code}")
            else:
                results.add_result("Category product filtering", False, "No categories found")
        else:
            results.add_result("Category product filtering", False, f"HTTP {resp.status_code}")
    except Exception as e:
        results.add_result("Category product filtering", False, f"Exception: {str(e)}")

def test_coupon_flow(results):
    """Test 2: Coupon flow - create, validate, claim discount, update, delete"""
    print("\n🎫 Testing Coupon Flow...")
    
    test_coupon_code = "TESTPCT10"
    
    try:
        # 1. Create test coupon
        coupon_data = {
            "code": test_coupon_code,
            "discount_type": "percentage",
            "discount_value": 10,
            "min_order_amount": 0,
            "max_uses": 100,
            "expiry_days": 30,
            "show_on_cart": True,
            "is_active": True,
            "description": "Test coupon"
        }
        
        resp = requests.post(f"{BASE_URL}/admin/coupons", headers=HEADERS, json=coupon_data)
        if resp.status_code == 200:
            results.add_result("Create test coupon", True, f"Created {test_coupon_code}")
        else:
            results.add_result("Create test coupon", False, f"HTTP {resp.status_code}: {resp.text}")
            return  # Can't continue without coupon
        
        # 2. Verify coupon appears in public list
        resp = requests.get(f"{BASE_URL}/coupons/public")
        if resp.status_code == 200:
            public_coupons = resp.json()
            test_coupon_found = any(c["code"] == test_coupon_code for c in public_coupons)
            if test_coupon_found:
                results.add_result("Coupon in public list", True, f"{test_coupon_code} found in public list")
            else:
                results.add_result("Coupon in public list", False, f"{test_coupon_code} not found in public list")
        else:
            results.add_result("Coupon in public list", False, f"HTTP {resp.status_code}: {resp.text}")
        
        # 3. Validate coupon with cart total 1000
        resp = requests.post(f"{BASE_URL}/validate-coupon?code={test_coupon_code}&cart_total=1000")
        if resp.status_code == 200:
            validation = resp.json()
            expected_discount = 100  # 10% of 1000
            actual_discount = validation.get("discount", 0)
            if actual_discount == expected_discount:
                results.add_result("Coupon validation", True, f"Discount calculated correctly: ₹{actual_discount}")
            else:
                results.add_result("Coupon validation", False, 
                                 f"Expected discount ₹{expected_discount}, got ₹{actual_discount}")
        else:
            results.add_result("Coupon validation", False, f"HTTP {resp.status_code}: {resp.text}")
        
        # 4. Test invalid coupon
        resp = requests.post(f"{BASE_URL}/validate-coupon?code=NONEXIST&cart_total=1000")
        if resp.status_code >= 400:
            results.add_result("Invalid coupon rejection", True, "Invalid coupon correctly rejected")
        else:
            results.add_result("Invalid coupon rejection", False, "Invalid coupon was accepted")
        
        # 5. Test claim discount (popup lead)
        claim_data = {
            "phone": "9876543210",
            "session_id": "test-session",
            "page": "homepage"
        }
        resp = requests.post(f"{BASE_URL}/claim-discount", json=claim_data)
        if resp.status_code == 200:
            claim_result = resp.json()
            if claim_result.get("success"):
                results.add_result("Claim discount", True, "Discount claimed successfully")
                
                # Test duplicate claim
                resp = requests.post(f"{BASE_URL}/claim-discount", json=claim_data)
                if resp.status_code == 200:
                    duplicate_result = resp.json()
                    if duplicate_result.get("already_claimed"):
                        results.add_result("Duplicate claim prevention", True, "Duplicate claim correctly prevented")
                    else:
                        results.add_result("Duplicate claim prevention", False, "Duplicate claim was allowed")
                else:
                    results.add_result("Duplicate claim prevention", False, f"HTTP {resp.status_code}")
            else:
                results.add_result("Claim discount", False, f"Claim failed: {claim_result}")
        else:
            results.add_result("Claim discount", False, f"HTTP {resp.status_code}: {resp.text}")
        
        # 6. Update coupon
        update_data = {"discount_value": 15}
        resp = requests.put(f"{BASE_URL}/admin/coupons/{test_coupon_code}", headers=HEADERS, json=update_data)
        if resp.status_code == 200:
            # Verify update
            resp = requests.get(f"{BASE_URL}/admin/coupons", headers=HEADERS)
            if resp.status_code == 200:
                coupons = resp.json()
                test_coupon = next((c for c in coupons if c["code"] == test_coupon_code), None)
                if test_coupon and test_coupon.get("discount_value") == 15:
                    results.add_result("Update coupon", True, "Coupon discount updated to 15%")
                else:
                    results.add_result("Update coupon", False, "Coupon update not reflected")
            else:
                results.add_result("Update coupon", False, "Could not verify update")
        else:
            results.add_result("Update coupon", False, f"HTTP {resp.status_code}: {resp.text}")
        
        # 7. Delete test coupon (cleanup)
        resp = requests.delete(f"{BASE_URL}/admin/coupons/{test_coupon_code}", headers=HEADERS)
        if resp.status_code == 200:
            results.add_result("Delete test coupon", True, "Test coupon cleaned up")
        else:
            results.add_result("Delete test coupon", False, f"HTTP {resp.status_code}: {resp.text}")
            
    except Exception as e:
        results.add_result("Coupon flow", False, f"Exception: {str(e)}")

def test_tbl_cart_blocking(results):
    """Test 3: TBL (To Be Launched) products are blocked from cart"""
    print("\n🚫 Testing TBL Add-to-Cart Blocking...")
    
    try:
        # Get products with active_only=false to see TBL products
        resp = requests.get(f"{BASE_URL}/products?active_only=false")
        if resp.status_code == 200:
            products = resp.json()
            tbl_products = [p for p in products if p.get("is_to_be_launched")]
            
            if not tbl_products:
                # Create a TBL product for testing
                test_product_data = {
                    "slug": "test-tbl-product",
                    "name": "Test TBL Product",
                    "short_name": "Test TBL",
                    "niche": "anti-aging",
                    "category": "serum",
                    "mrp": 999,
                    "prepaid_price": 599,
                    "cod_price": 699,
                    "is_to_be_launched": True,
                    "launch_date": "2025-02-15T00:00:00Z",
                    "is_active": True
                }
                
                resp = requests.post(f"{BASE_URL}/admin/products", headers=HEADERS, json=test_product_data)
                if resp.status_code == 200:
                    tbl_product_slug = "test-tbl-product"
                    results.add_result("Create TBL test product", True, "Created TBL product for testing")
                else:
                    results.add_result("Create TBL test product", False, f"HTTP {resp.status_code}: {resp.text}")
                    return
            else:
                tbl_product_slug = tbl_products[0]["slug"]
                results.add_result("Find TBL product", True, f"Found TBL product: {tbl_product_slug}")
            
            # Test cart validation with TBL product
            cart_data = {
                "items": [{"product_slug": tbl_product_slug, "quantity": 1}],
                "payment_method": "prepaid"
            }
            
            resp = requests.post(f"{BASE_URL}/cart/validate", json=cart_data)
            if resp.status_code == 200:
                cart_result = resp.json()
                # TBL products should be filtered out, so items should be empty
                if not cart_result.get("items"):
                    results.add_result("TBL cart filtering", True, "TBL product correctly filtered from cart")
                else:
                    results.add_result("TBL cart filtering", False, "TBL product was not filtered from cart")
            elif resp.status_code == 400:
                # Alternative: API returns 400 error for TBL products
                results.add_result("TBL cart blocking", True, "TBL product correctly blocked with 400 error")
            else:
                results.add_result("TBL cart blocking", False, f"Unexpected response: HTTP {resp.status_code}")
            
            # Cleanup test product if we created it
            if tbl_product_slug == "test-tbl-product":
                resp = requests.delete(f"{BASE_URL}/admin/products/test-tbl-product", headers=HEADERS)
                if resp.status_code == 200:
                    results.add_result("Cleanup TBL test product", True, "Test product cleaned up")
                
        else:
            results.add_result("Get products for TBL test", False, f"HTTP {resp.status_code}: {resp.text}")
            
    except Exception as e:
        results.add_result("TBL cart blocking", False, f"Exception: {str(e)}")

def test_customer_admin_popup_leads(results):
    """Test 4: Customer admin includes popup phone leads"""
    print("\n👥 Testing Customer Admin Popup Leads...")
    
    try:
        # Get admin customers list
        resp = requests.get(f"{BASE_URL}/admin/customers", headers=HEADERS)
        if resp.status_code == 200:
            customer_data = resp.json()
            customers = customer_data.get("customers", [])
            
            # Look for the phone number we used in coupon test (9876543210)
            test_phone = "9876543210"
            popup_customer = None
            
            for customer in customers:
                if customer.get("phone") == test_phone and customer.get("source") == "popup":
                    popup_customer = customer
                    break
            
            if popup_customer:
                results.add_result("Popup lead in customer admin", True, 
                                 f"Found popup lead {test_phone} with source=popup")
            else:
                # Check if phone exists with any source
                any_customer = next((c for c in customers if c.get("phone") == test_phone), None)
                if any_customer:
                    results.add_result("Popup lead in customer admin", False, 
                                     f"Phone {test_phone} found but source={any_customer.get('source')}, not 'popup'")
                else:
                    results.add_result("Popup lead in customer admin", False, 
                                     f"Phone {test_phone} not found in customer admin")
        else:
            results.add_result("Customer admin access", False, f"HTTP {resp.status_code}: {resp.text}")
            
    except Exception as e:
        results.add_result("Customer admin popup leads", False, f"Exception: {str(e)}")

def test_site_settings_bundle_hero(results):
    """Test 5: Site settings bundle_hero_image update and retrieval"""
    print("\n⚙️ Testing Site Settings Bundle Hero Image...")
    
    try:
        # Get current site settings
        resp = requests.get(f"{BASE_URL}/site-settings")
        if resp.status_code == 200:
            current_settings = resp.json()
            original_bundle_hero = current_settings.get("bundle_hero_image")
            results.add_result("Get site settings", True, f"Current bundle_hero_image: {original_bundle_hero}")
            
            # Update bundle_hero_image
            test_image_url = "https://example.com/test-banner.jpg"
            update_data = {"bundle_hero_image": test_image_url}
            
            resp = requests.put(f"{BASE_URL}/admin/site-settings", headers=HEADERS, json=update_data)
            if resp.status_code == 200:
                results.add_result("Update bundle_hero_image", True, "Settings update successful")
                
                # Verify the update
                resp = requests.get(f"{BASE_URL}/site-settings")
                if resp.status_code == 200:
                    updated_settings = resp.json()
                    new_bundle_hero = updated_settings.get("bundle_hero_image")
                    
                    if new_bundle_hero == test_image_url:
                        results.add_result("Verify bundle_hero_image update", True, 
                                         f"bundle_hero_image correctly updated to {test_image_url}")
                    else:
                        results.add_result("Verify bundle_hero_image update", False, 
                                         f"Expected {test_image_url}, got {new_bundle_hero}")
                else:
                    results.add_result("Verify bundle_hero_image update", False, 
                                     f"HTTP {resp.status_code}: {resp.text}")
                
                # Restore original value
                if original_bundle_hero is not None:
                    restore_data = {"bundle_hero_image": original_bundle_hero}
                    resp = requests.put(f"{BASE_URL}/admin/site-settings", headers=HEADERS, json=restore_data)
                    if resp.status_code == 200:
                        results.add_result("Restore original bundle_hero_image", True, "Original value restored")
                    else:
                        results.add_result("Restore original bundle_hero_image", False, 
                                         f"HTTP {resp.status_code}: {resp.text}")
            else:
                results.add_result("Update bundle_hero_image", False, f"HTTP {resp.status_code}: {resp.text}")
        else:
            results.add_result("Get site settings", False, f"HTTP {resp.status_code}: {resp.text}")
            
    except Exception as e:
        results.add_result("Site settings bundle hero", False, f"Exception: {str(e)}")

def main():
    print("🧪 Celesta Glow Backend API Testing")
    print(f"Base URL: {BASE_URL}")
    print(f"Admin Token: {ADMIN_TOKEN}")
    print("="*60)
    
    results = TestResults()
    
    # Run all tests
    test_niche_separation(results)
    test_coupon_flow(results)
    test_tbl_cart_blocking(results)
    test_customer_admin_popup_leads(results)
    test_site_settings_bundle_hero(results)
    
    # Print summary
    success = results.summary()
    
    if success:
        print("\n🎉 All tests passed!")
        sys.exit(0)
    else:
        print(f"\n💥 {results.failed} test(s) failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()