#!/usr/bin/env python3
"""
Celesta Glow Backend Focused Re-test
Quick re-test of specific areas after recent changes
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
        print(f"FOCUSED RE-TEST SUMMARY: {self.passed} passed, {self.failed} failed")
        print(f"{'='*60}")
        
        if self.failed > 0:
            print("\nFAILED TESTS:")
            for result in self.results:
                if not result["passed"]:
                    print(f"❌ {result['test']}: {result['details']}")
        
        return self.failed == 0

def test_public_coupons_on_cart(results):
    """Test 1: Public coupons now show on cart by default (high priority)"""
    print("\n🎫 Testing Public Coupons on Cart...")
    
    try:
        # GET /api/coupons/public — confirm at least 4 coupons returned
        resp = requests.get(f"{BASE_URL}/coupons/public")
        if resp.status_code == 200:
            public_coupons = resp.json()
            
            # Check we have at least 4 coupons
            if len(public_coupons) >= 4:
                results.add_result("Public coupons count", True, 
                                 f"Found {len(public_coupons)} public coupons (≥4 required)")
            else:
                results.add_result("Public coupons count", False, 
                                 f"Found only {len(public_coupons)} public coupons, need ≥4")
            
            # Check for expected coupons: WELCOME50, plus monthly auto-gen like APR26 / APRGLOW / MAYEARLY
            expected_codes = ["WELCOME50"]
            monthly_patterns = ["APR26", "APRGLOW", "MAYEARLY"]
            
            found_codes = [c["code"] for c in public_coupons]
            
            # Check WELCOME50
            if "WELCOME50" in found_codes:
                results.add_result("WELCOME50 coupon present", True, "WELCOME50 found in public coupons")
            else:
                results.add_result("WELCOME50 coupon present", False, "WELCOME50 not found in public coupons")
            
            # Check for monthly codes
            monthly_found = [code for code in found_codes if any(pattern in code for pattern in monthly_patterns)]
            if monthly_found:
                results.add_result("Monthly auto-gen coupons", True, 
                                 f"Found monthly coupons: {', '.join(monthly_found)}")
            else:
                results.add_result("Monthly auto-gen coupons", False, 
                                 "No monthly auto-generated coupons found")
            
            # Check each coupon has required fields: code, discount_type, discount_value, description (non-empty), expiry_date
            for coupon in public_coupons:
                code = coupon.get("code", "")
                required_fields = ["code", "discount_type", "discount_value", "description", "expiry_date"]
                missing_fields = [field for field in required_fields if not coupon.get(field)]
                
                if not missing_fields and coupon.get("description", "").strip():
                    results.add_result(f"Coupon {code} fields complete", True, 
                                     f"All required fields present with non-empty description")
                else:
                    missing_desc = "empty description" if not coupon.get("description", "").strip() else ""
                    all_missing = missing_fields + ([missing_desc] if missing_desc else [])
                    results.add_result(f"Coupon {code} fields complete", False, 
                                     f"Missing/empty: {', '.join(all_missing)}")
        else:
            results.add_result("Get public coupons", False, f"HTTP {resp.status_code}: {resp.text}")
            
    except Exception as e:
        results.add_result("Public coupons test", False, f"Exception: {str(e)}")

def test_coupon_validation_samples(results):
    """Test 2: Coupon validation works for the sample codes (high priority)"""
    print("\n✅ Testing Coupon Validation for Sample Codes...")
    
    try:
        # Test WELCOME50 with cart_total=999 (should succeed, cart >= min_order_amount 499)
        resp = requests.post(f"{BASE_URL}/validate-coupon?code=WELCOME50&cart_total=999")
        if resp.status_code == 200:
            validation = resp.json()
            discount = validation.get("discount", 0)
            if discount == 50:  # Fixed discount of 50
                results.add_result("WELCOME50 validation (cart=999)", True, 
                                 f"Validation successful, discount=₹{discount} (fixed)")
            else:
                results.add_result("WELCOME50 validation (cart=999)", False, 
                                 f"Expected discount=50, got {discount}")
        else:
            results.add_result("WELCOME50 validation (cart=999)", False, 
                             f"HTTP {resp.status_code}: {resp.text}")
        
        # Test WELCOME50 with cart_total=300 (should fail, below min order)
        resp = requests.post(f"{BASE_URL}/validate-coupon?code=WELCOME50&cart_total=300")
        if resp.status_code >= 400:
            results.add_result("WELCOME50 validation (cart=300)", True, 
                             "Correctly rejected for cart below minimum order amount")
        else:
            results.add_result("WELCOME50 validation (cart=300)", False, 
                             "Should have failed for cart below minimum order amount")
        
        # Test APR26 with cart_total=999 (should succeed with discount=25 fixed)
        resp = requests.post(f"{BASE_URL}/validate-coupon?code=APR26&cart_total=999")
        if resp.status_code == 200:
            validation = resp.json()
            discount = validation.get("discount", 0)
            if discount == 25:  # Fixed discount of 25
                results.add_result("APR26 validation (cart=999)", True, 
                                 f"Validation successful, discount=₹{discount} (fixed)")
            else:
                results.add_result("APR26 validation (cart=999)", False, 
                                 f"Expected discount=25, got {discount}")
        elif resp.status_code == 404:
            results.add_result("APR26 validation (cart=999)", False, 
                             "APR26 coupon not found - may need to be created")
        else:
            results.add_result("APR26 validation (cart=999)", False, 
                             f"HTTP {resp.status_code}: {resp.text}")
            
    except Exception as e:
        results.add_result("Coupon validation test", False, f"Exception: {str(e)}")

def test_niche_separation_sanity(results):
    """Test 3: Niche separation still intact (sanity check)"""
    print("\n🔍 Testing Niche Separation Sanity Check...")
    
    try:
        niches = ["anti-aging", "skincare", "cosmetics"]
        all_products = {}
        
        # Get products for each niche
        for niche in niches:
            resp = requests.get(f"{BASE_URL}/products?niche={niche}")
            if resp.status_code == 200:
                products = resp.json()
                all_products[niche] = [p["slug"] for p in products]
                results.add_result(f"Get {niche} products", True, 
                                 f"Retrieved {len(products)} {niche} products")
            else:
                results.add_result(f"Get {niche} products", False, 
                                 f"HTTP {resp.status_code}: {resp.text}")
                all_products[niche] = []
        
        # Check for overlap between niches
        overlap_found = False
        for i, niche1 in enumerate(niches):
            for niche2 in niches[i+1:]:
                overlap = set(all_products[niche1]) & set(all_products[niche2])
                if overlap:
                    overlap_found = True
                    results.add_result(f"No overlap {niche1} vs {niche2}", False, 
                                     f"Found overlapping products: {', '.join(list(overlap)[:3])}")
                else:
                    results.add_result(f"No overlap {niche1} vs {niche2}", True, 
                                     "No product overlap detected")
        
        if not overlap_found:
            results.add_result("Niche separation integrity", True, 
                             "Zero overlap confirmed across all niches")
            
    except Exception as e:
        results.add_result("Niche separation sanity", False, f"Exception: {str(e)}")

def test_site_settings_sanity(results):
    """Test 4: Site settings sanity check"""
    print("\n⚙️ Testing Site Settings Sanity Check...")
    
    try:
        # GET /api/site-settings — confirm response is a dict (non-error)
        resp = requests.get(f"{BASE_URL}/site-settings")
        if resp.status_code == 200:
            settings = resp.json()
            if isinstance(settings, dict):
                results.add_result("Site settings GET", True, 
                                 f"Retrieved settings dict with {len(settings)} keys")
            else:
                results.add_result("Site settings GET", False, 
                                 f"Expected dict, got {type(settings)}")
        else:
            results.add_result("Site settings GET", False, 
                             f"HTTP {resp.status_code}: {resp.text}")
        
        # PUT /api/admin/site-settings with body {bundle_hero_image:"https://example.com/x.jpg"} → 200
        test_data = {"bundle_hero_image": "https://example.com/x.jpg"}
        resp = requests.put(f"{BASE_URL}/admin/site-settings", headers=HEADERS, json=test_data)
        if resp.status_code == 200:
            results.add_result("Site settings PUT", True, 
                             "bundle_hero_image update successful")
        else:
            results.add_result("Site settings PUT", False, 
                             f"HTTP {resp.status_code}: {resp.text}")
            
    except Exception as e:
        results.add_result("Site settings sanity", False, f"Exception: {str(e)}")

def main():
    print("🧪 Celesta Glow Backend Focused Re-test")
    print(f"Base URL: {BASE_URL}")
    print(f"Admin Token: {ADMIN_TOKEN}")
    print("="*60)
    
    results = TestResults()
    
    # Run focused tests
    test_public_coupons_on_cart(results)
    test_coupon_validation_samples(results)
    test_niche_separation_sanity(results)
    test_site_settings_sanity(results)
    
    # Print summary
    success = results.summary()
    
    if success:
        print("\n🎉 All focused re-tests passed!")
        sys.exit(0)
    else:
        print(f"\n💥 {results.failed} focused test(s) failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()