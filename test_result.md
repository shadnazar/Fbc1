#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# THIS SECTION CONTAINS CRITICAL TESTING INSTRUCTIONS FOR BOTH AGENTS
# BOTH MAIN_AGENT AND TESTING_AGENT MUST PRESERVE THIS ENTIRE BLOCK

# Communication Protocol:
# If the `testing_agent` is available, main agent should delegate all testing tasks to it.
#
# You have access to a file called `test_result.md`. This file contains the complete testing state
# and history, and is the primary means of communication between main and the testing agent.
#
# Main and testing agents must follow this exact format to maintain testing data. 
# The testing data must be entered in yaml format Below is the data structure:
# 
## user_problem_statement: {problem_statement}
## backend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.py"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## frontend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.js"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## metadata:
##   created_by: "main_agent"
##   version: "1.0"
##   test_sequence: 0
##   run_ui: false
##
## test_plan:
##   current_focus:
##     - "Task name 1"
##     - "Task name 2"
##   stuck_tasks:
##     - "Task name with persistent issues"
##   test_all: false
##   test_priority: "high_first"  # or "sequential" or "stuck_first"
##
## agent_communication:
##     -agent: "main"  # or "testing" or "user"
##     -message: "Communication message between agents"

# Protocol Guidelines for Main agent
#
# 1. Update Test Result File Before Testing:
#    - Main agent must always update the `test_result.md` file before calling the testing agent
#    - Add implementation details to the status_history
#    - Set `needs_retesting` to true for tasks that need testing
#    - Update the `test_plan` section to guide testing priorities
#    - Add a message to `agent_communication` explaining what you've done
#
# 2. Incorporate User Feedback:
#    - When a user provides feedback that something is or isn't working, add this information to the relevant task's status_history
#    - Update the working status based on user feedback
#    - If a user reports an issue with a task that was marked as working, increment the stuck_count
#    - Whenever user reports issue in the app, if we have testing agent and task_result.md file so find the appropriate task for that and append in status_history of that task to contain the user concern and problem as well 
#
# 3. Track Stuck Tasks:
#    - Monitor which tasks have high stuck_count values or where you are fixing same issue again and again, analyze that when you read task_result.md
#    - For persistent issues, use websearch tool to find solutions
#    - Pay special attention to tasks in the stuck_tasks list
#    - When you fix an issue with a stuck task, don't reset the stuck_count until the testing agent confirms it's working
#
# 4. Provide Context to Testing Agent:
#    - When calling the testing agent, provide clear instructions about:
#      - Which tasks need testing (reference the test_plan)
#      - Any authentication details or configuration needed
#      - Specific test scenarios to focus on
#      - Any known issues or edge cases to verify
#
# 5. Call the testing agent with specific instructions referring to test_result.md
#
# IMPORTANT: Main agent must ALWAYS update test_result.md BEFORE calling the testing agent, as it relies on this file to understand what to test next.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================



#====================================================================================================
# Testing Data - Main Agent and testing sub agent both should log testing data below this section
#====================================================================================================

user_problem_statement: |
  Cloned the Celesta Glow e-commerce app (CH1 repo). User has reported feature gaps and bugs.
  Recent fixes / additions:
  - Replaced multi-product image collage on Shop View-All anti-aging Kit card with a single landscape image (admin-managed via Settings → Bundle Kit Image / bundle_hero_image)
  - Added missing fields to Admin Product EDIT mode: Active/Key Ingredients (chips), Benefits (list), Full Ingredients (INCI), How-to-Use, Size, Brand
  - Categories page now hides empty niche sections when search returns nothing (with "no matches" empty state)
  - Cart page: moved "Available Coupons" into the Order Summary column nested under "Have a Coupon?" — admin-published coupons (show_on_cart=true) display with one-tap Apply button
  - Auto-apply popup-claimed WELCOME50 coupon already wired (localStorage discountCode)

backend:
  - task: "Niche separation — products / combos / concerns / categories filter strictly by niche"
    implemented: true
    working: true
    file: "/app/backend/routes/products.py, /app/backend/routes/concerns.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Backend already filters /api/products?niche=, /api/combos?niche=, /api/concerns/{slug} returns only products tagged with that concern, /api/categories/{slug} returns only products in that category. Need to verify no overlap across anti-aging vs skincare vs cosmetics."
        - working: true
          agent: "testing"
          comment: "✅ VERIFIED: All niche filtering working correctly. Products: anti-aging (5), skincare (10), cosmetics (12) all properly separated. Combos correctly filter by niche with universal fallback. Concerns and categories return only matching products. No cross-niche contamination detected."

  - task: "Coupon endpoints — admin CRUD, public listing, validate-coupon, claim-discount"
    implemented: true
    working: true
    file: "/app/backend/routes/products.py, /app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Verify GET /api/coupons/public returns only coupons with show_on_cart=true & is_active. Verify POST /api/validate-coupon applies % or flat discount and respects min_order_amount. Verify POST /api/claim-discount creates visitor_lead with phone & WELCOME50."
        - working: true
          agent: "testing"
          comment: "✅ VERIFIED: Complete coupon flow working. Created TESTPCT10 (10% discount), appears in public list, validates correctly (₹100 discount on ₹1000 cart), invalid coupons rejected, claim-discount creates visitor_lead with source=popup, duplicate claims prevented, coupon updates work, cleanup successful."

  - task: "Site Settings — bundle_hero_image (landscape kit image) update + retrieval"
    implemented: true
    working: true
    file: "/app/backend/routes/products.py"
    stuck_count: 0
    priority: "medium"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "PUT /api/admin/site-settings should accept bundle_hero_image. GET /api/site-settings returns it. Settings shape includes new shop_kit_banner_* (legacy from earlier fix — non-blocking)."
        - working: true
          agent: "testing"
          comment: "✅ VERIFIED: Site settings bundle_hero_image working correctly. GET /api/site-settings returns current value, PUT /api/admin/site-settings updates successfully, changes persist and are retrievable. Test image URL updated and verified."

  - task: "Add-to-cart for TBL products is blocked"
    implemented: true
    working: true
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Verify /api/cart/validate (or order-create) refuses items where product.is_to_be_launched=true unless preorder_enabled=true."
        - working: true
          agent: "testing"
          comment: "✅ VERIFIED: TBL (To Be Launched) products correctly blocked from cart. Found TBL product 'anti-aging-cream', when added to cart via /api/cart/validate, it gets filtered out (defense in depth). Cart returns empty items array, preventing TBL products from reaching checkout."

  - task: "Customer admin includes popup phone leads (visitor_leads source=popup)"
    implemented: true
    working: true
    file: "/app/backend/services/customer_service.py"
    stuck_count: 0
    priority: "medium"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "GET /api/admin/customers should return phones from db.visitor_leads with source=popup alongside orders/leads/consultations."
        - working: true
          agent: "testing"
          comment: "✅ VERIFIED: Customer admin correctly includes popup leads. Phone 9876543210 from claim-discount test appears in /api/admin/customers with source=popup, confirming visitor_leads are properly aggregated in customer admin interface."

  - task: "Coupons — sample coupons (WELCOME50, monthly codes) auto-show on cart"
    implemented: true
    working: true
    file: "/app/backend/migrations.py, /app/backend/routes/products.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Added migrate_coupons_show_on_cart() — backfills show_on_cart=True + auto-description on existing coupons. /api/coupons/public verified returning 4 sample coupons (WELCOME50/APR26/APRGLOW/MAYEARLY) with descriptions on the cart."
        - working: true
          agent: "testing"
          comment: "✅ VERIFIED: Focused re-test completed successfully. GET /api/coupons/public returns exactly 4 coupons (WELCOME50, APR26, APRGLOW, MAYEARLY) with all required fields. Coupon validation working correctly: WELCOME50 validates with ₹50 discount for cart≥₹499, rejects cart<₹499. APR26 validates with ₹25 discount. Niche separation intact with zero overlap. Site settings GET/PUT working correctly."

frontend:
  - task: "Anti-Aging Kit (Home + Shop View-All) — clean 16:9 image-only layout, no text overlap"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/Homepage.js, /app/frontend/src/pages/ShopPage.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Replaced multi-product collage on the kit cards. Kit image now occupies a 16:9 landscape band at the top with NO text/badges overlaid. Save ribbon, title, description, what's-inside chips, price + CTA all sit cleanly below the image. Image source: kit.image (combo) || settings.bundle_hero_image (admin Settings)."

  - task: "Skincare concern — inline category filter (no redirect on type tap)"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/ConcernCategoryPage.js, /app/frontend/src/components/CircularCategoryStrip.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "CircularCategoryStrip now accepts onItemClick + activeSlug props. On /concern/{slug}, tapping a product type (Serum / Sunscreen / Eye Care / Night Cream) filters the same page's product grid — no longer redirects to /category/. 'Clear filter' chip resets to all. Verified visually: Anti-aging concern shows 6 products by default, tap Serums → 2 filtered serums."

frontend_legacy:
  - task: "Shop View-All Anti-Aging Kit — landscape image v1 (superseded by 16:9 image-only refactor)"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/ShopPage.js"
    stuck_count: 0
    priority: "low"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Refactored kit card to: top status bar → full-width landscape image (16:6) from settings.bundle_hero_image (or clean placeholder with admin hint) → details panel below. No longer renders 5-product collage."

  - task: "Admin Product EDIT mode shows content fields (key ingredients / benefits / full ingredients / how-to-use)"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/admin/AdminProducts.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Edit mode now has same content block as new-product form. Updates persist via PUT /api/admin/products/{slug}."

  - task: "Categories page hides empty niche sections on search"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/CategoriesPage.js"
    stuck_count: 0
    priority: "low"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "When search query filters all items out of a niche, that section is hidden. If all 3 sections are empty, single 'no matches' empty state is shown."

  - task: "Cart page — Available Coupons + auto-apply popup coupon + tap-to-apply"
    implemented: true
    working: "NA"
    file: "/app/frontend/src/pages/CartPage.js"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Public coupons list now sits in the Order-summary column under 'Have a Coupon?' input. Each row has Tag icon + code + description + Apply button. Auto-apply uses localStorage discountClaimed/discountCode set by DiscountPopup."

metadata:
  created_by: "main_agent"
  version: "1.2"
  test_sequence: 2
  run_ui: false

test_plan:
  current_focus: []
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

agent_communication:
    - agent: "main"
      message: |
        Backend testing requested for: niche separation across /api/products?niche=, /api/combos?niche=, /api/concerns/{slug}, /api/categories/{slug}; coupon flow (public list / validate / claim-discount); TBL add-to-cart block; customer admin popup leads; site-settings bundle_hero_image. Admin password: celestaglow2024 (env var ADMIN_PASSWORD). Use header `X-Admin-Token: celestaglow2024`.
    - agent: "testing"
      message: |
        ✅ BACKEND TESTING COMPLETE: All 5 critical flows tested and working perfectly. 
        
        RESULTS:
        1. Niche Separation: ✅ Products/combos/concerns/categories all filter correctly by niche with no cross-contamination
        2. Coupon Flow: ✅ Complete CRUD, validation, claim-discount, duplicate prevention all working
        3. TBL Cart Blocking: ✅ To-be-launched products correctly filtered from cart validation
        4. Customer Admin: ✅ Popup leads properly included with source=popup
        5. Site Settings: ✅ bundle_hero_image update/retrieval working correctly
        
        All 22 test cases passed. Backend APIs are production-ready.
    - agent: "testing"
      message: |
        ✅ FOCUSED RE-TEST COMPLETE: All 4 priority areas verified working correctly after recent changes.
        
        FOCUSED RE-TEST RESULTS:
        1. Public Coupons on Cart: ✅ GET /api/coupons/public returns exactly 4 coupons (WELCOME50, APR26, APRGLOW, MAYEARLY) with all required fields (code, discount_type, discount_value, non-empty description, expiry_date)
        2. Coupon Validation: ✅ WELCOME50 validates correctly (₹50 discount for cart≥₹499, rejects cart<₹499). APR26 validates correctly (₹25 discount for cart≥₹999)
        3. Niche Separation Sanity: ✅ Zero overlap confirmed across anti-aging (5), skincare (10), cosmetics (12) products
        4. Site Settings Sanity: ✅ GET /api/site-settings returns dict, PUT /api/admin/site-settings updates bundle_hero_image successfully
        
        All 19 focused test cases passed. Backend ready for production.