from ddgs import DDGS


def search_products(item_name, target_sites=None):
    """
    Search for products using DuckDuckGo's search engine.

    Args:
        item_name (str): The name of the item to search for.
        target_sites (list, optional): A list of target sites to filter the search results. Defaults to None.
    """
    # 1. Build a site filter string if sites are provided
    site_query = ""
    if target_sites:
        sites_formatted = " OR ".join([f"site:{site}" for site in target_sites])
        site_query = f"({sites_formatted})"

    # Combine the main keyword with the target sites filter
    full_query = f"{item_name} {site_query}".strip()

    print(f"Searching for: '{full_query}'...\n")

    # 2. Perform the web search
    results_list = []
    with DDGS() as ddgs:
        # text() retrieves web results with title, link (href), and text snippets
        results = ddgs.text(full_query, max_results=10)
        
        for item in results:
            results_list.append({
                "title": item.get("title"),
                "url": item.get("href"),
                "snippet": item.get("body")
            })

    return results_list

if __name__ == "__main__":
    search_term = "Hamleys toys"
    
    # Restrict search to specific e-commerce platforms
    platforms = [
        "amazon.in", 
        "flipkart.com", 
        "myntra.com"
    ]

    search_results = search_products(search_term, target_sites=platforms)

    # Print out clean structured data
    for i, res in enumerate(search_results, 1):
        print(f"{i}. {res['title']}")
        print(f"   URL: {res['url']}")
        print(f"   Snippet: {res['snippet']}")
        print("-" * 50)


# RESULT:

# Searching for: 'Hamleys toys (site:amazon.in OR site:flipkart.com OR site:myntra.com)'...

# 1. Hamleys Toys - Buy Hamleys Toys Online at Best Prices in India | Flipkart.com
#    URL: https://www.flipkart.com/toys/hamleys~brand/pr?sid=tng
#    Snippet: These are the things that kids love to play with. This is an excellent way to keep your child busy and entertained. Explore Hamleys toys as there are many options available such as action figure playsets, puzzles, board games, dolls house with accessories, and much more.
# --------------------------------------------------
# 2. Hamleys Toys: Buy Hamleys Toys for Kids Online at Best Prices in India-Amazon.in
#    URL: https://www.amazon.in/hamleys-toy-shop/b?ie=UTF8&node=5491653031
#    Snippet: Hamleys toys: Buy the latest Hamleys toys at Amazon.in. Choose from a wide range of Hamleys toys at amazing prices, brands, offers. Great Discounts, Free Shipping, Cash on Delivery on Eligible purchases.
# --------------------------------------------------
# 3. Hamleys Soft Toys And Dolls
#    URL: https://www.myntra.com/hamleys-soft-toys-and-dolls
#    Snippet: Discover lovable soft toys and dolls on Myntra. Plush, playful, and perfect for hugs—bring home joy and smiles with our handpicked collection.
# --------------------------------------------------
# 4. Amazon.in: Hamleys: Soft Toys
#    URL: https://www.amazon.in/stores/Hamleys/page/4B987CD0-6CB3-4C1D-8C04-32CA87235799
#    Snippet: Hamleys Pugs at Play Spotty Walking Talking Dog Soft Toy | Interactive Animal Soft Toys for Kids Age 3Y+ | Birthday Gift for Kids | Stuffed Puppy Plush Animal Toy | Battery Operated Toys, Black-White
# --------------------------------------------------
# 5. Amazon.in: Hamleys
#    URL: https://www.amazon.in/stores/Hamleys/page/025C194C-E4B8-49DB-8E60-D9D24C2554AD
#    Snippet: Come with us on a journey of adventure and explore what Hamleys Toy Shop is all about!
# --------------------------------------------------
# 6. Amazon.in: Hamleys: Action Games & Toys
#    URL: https://www.amazon.in/stores/Hamleys/page/1AD4CA5F-C6A8-49F5-AA85-17E50A604118
#    Snippet: Nerf Alpha Strike Battalion Set - Includes 4 Blasters, 4 Half-Targets, and 25 Official Darts - Toys for Kids, Teens & Adults, Outdoor, for Boys and Girls Ages 8 Years Old and Up,Multicolor
# --------------------------------------------------
# 7. Amazon.in: ₹4,600 - ₹6,600 - Hamleys Toy Shop: Toys & Games
#    URL: https://www.amazon.in/Hamleys-Toy-Shop-Toys-Games/s?rh=n:5491653031,p_36:460000-660000
#    Snippet: Toys & Games · Hamleys Toy Shop · Action & Toy Figures · Arts & Crafts · Baby & Toddler Toys · Building & Construction Toys · Dress Up & Pretend Play · Games · Learning & Education · Musical Toy Instruments · Sport & Outdoor · Toy Vehicles · Brands · Hot Wheels ·
# --------------------------------------------------
# 8. Amazon.in: Hamleys: Hamleys
#    URL: https://www.amazon.in/stores/Hamleys/page/AF16A400-54E6-4CD1-8F36-30BB99FAE8F8
#    Snippet: Hamleys Pugs at Play Spotty Walking Talking Dog Soft Toy | Interactive Animal Soft Toys for Kids Age 3Y+ | Birthday Gift for Kids | Stuffed Puppy Plush Animal Toy | Battery Operated Toys, Black-White
# --------------------------------------------------
# 9. Hamleys Toys And Games - Buy Hamleys Toys And Games Online at Best Prices in India | Flipkart.com
#    URL: https://www.flipkart.com/all/toys-and-games/hamleys~brand/pr?sid=all,tng
#    Snippet: These are the things that kids love to play with. This is an excellent way to keep your child busy and entertained. Explore Hamleys toys as there are many options available such as action figure playsets, puzzles, board games, dolls house with accessories, and much more.
# --------------------------------------------------
# 10. Amazon.in: Hamleys Toys
#    URL: https://www.amazon.in/hamleys-toys/s?k=hamleys+toys
#    Snippet: Hamleys Pugs at Play Goldie Walking Talking Dog Soft Toy | Interactive Animal Soft Toys for Kids Age 3Y+ | Birthday Gift for Kids | Stuffed Puppy Plush Animal Toy (Light Brown) · Hamleys Pugs at Play Peanut Walking Talking Dog Soft Toy | Interactive Animal Soft Toys for Kids Age 3Y+ | Birthday ...
# --------------------------------------------------