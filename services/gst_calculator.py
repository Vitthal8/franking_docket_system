"""
GST Calculator Service
Handles all GST-related calculations for franking dockets
"""

from decimal import Decimal
from typing import Dict, List
from config.gst_rules import GSTRules
from models.article import Article


class GSTCalculator:
    """
    Service class for GST calculations
    Provides methods to calculate GST for articles and aggregate totals
    """
    
    @staticmethod
    def calculate_article_gst(rate: float, count: int, weight: int = 0) -> Dict:
        """
        Calculate GST breakdown for a single article
        
        Args:
            rate: Article rate per piece
            count: Number of articles
            weight: Weight in grams (optional, for reference)
            
        Returns:
            Dictionary with all calculated values
        """
        # Get GST breakdown from rules
        breakdown = GSTRules.calculate_gst_breakdown(rate, count)
        
        # Add article type
        article_type = GSTRules.get_article_type(rate)
        
        return {
            'article_type': article_type,
            'net_value': float(breakdown['net_value']),
            'net_postage': float(breakdown['net_postage']),
            'gst_applicable': breakdown['gst_applicable'],
            'gst_percentage': float(breakdown['gst_percentage']),
            'taxable_value': float(breakdown['taxable_value']),
            'cgst': float(breakdown['cgst']),
            'sgst': float(breakdown['sgst']),
            'gst_round_off': float(breakdown['gst_round_off']),
            'total_gst': float(breakdown['total_gst']),
            'total_value': float(breakdown['total_value'])
        }
    
    @staticmethod
    def create_article_from_input(
        rate: float,
        count: int,
        weight: int,
        docket_id: int = None,
        cm_before: float = 0.0,
        cm_after: float = 0.0,
        asc_before: float = 0.0,
        asc_after: float = 0.0,
        dispatch_no: int = 0,
    ) -> Article:
        """
        Create an Article object with calculated GST values and meter snapshot.

        Args:
            rate: Article rate per piece
            count: Number of articles
            weight: Weight in grams
            docket_id: Docket ID (optional)
            cm_before/after: Credit meter before/after this row
            asc_before/after: Ascending meter before/after this row
            dispatch_no: Cumulative dispatch serial number for this row
        """
        calc = GSTCalculator.calculate_article_gst(rate, count, weight)

        article = Article(
            docket_id=docket_id,
            article_type=calc['article_type'],
            article_rate=rate,
            article_count=count,
            weight_grams=weight,
            net_value=calc['net_value'],
            net_postage=calc['net_postage'],
            gst_applicable=calc['gst_applicable'],
            gst_percentage=calc['gst_percentage'],
            taxable_value=calc['taxable_value'],
            cgst=calc['cgst'],
            sgst=calc['sgst'],
            gst_round_off=calc['gst_round_off'],
            total_gst=calc['total_gst'],
            total_value=calc['total_value'],
            cm_before=cm_before,
            cm_after=cm_after,
            asc_before=asc_before,
            asc_after=asc_after,
            dispatch_no=dispatch_no,
        )

        return article
    
    @staticmethod
    def calculate_docket_totals(articles: List[Article]) -> Dict:
        """
        Calculate aggregate totals for a list of articles
        
        Args:
            articles: List of Article instances
            
        Returns:
            Dictionary with docket-level totals
        """
        total_postage = Decimal('0.00')
        total_cgst = Decimal('0.00')
        total_sgst = Decimal('0.00')
        total_gst_round_off = Decimal('0.00')
        total_gst = Decimal('0.00')
        grand_total = Decimal('0.00')
        total_article_count = 0
        
        for article in articles:
            total_postage += Decimal(str(article.net_postage))
            total_cgst += Decimal(str(article.cgst))
            total_sgst += Decimal(str(article.sgst))
            total_gst_round_off += Decimal(str(article.gst_round_off))
            total_gst += Decimal(str(article.total_gst))
            grand_total += Decimal(str(article.total_value))
            total_article_count += article.article_count
        
        # Round all totals
        return {
            'total_postage': float(total_postage.quantize(Decimal('0.01'))),
            'total_cgst': float(total_cgst.quantize(Decimal('0.01'))),
            'total_sgst': float(total_sgst.quantize(Decimal('0.01'))),
            'total_gst_round_off': float(total_gst_round_off.quantize(Decimal('0.01'))),
            'total_gst': float(total_gst.quantize(Decimal('0.01'))),
            'grand_total': float(grand_total.quantize(Decimal('0.01'))),
            'total_articles': len(articles),
            'total_article_count': total_article_count
        }
    
    @staticmethod
    def get_rate_breakdown_summary(articles: List[Article]) -> List[Dict]:
        """
        Get a summary breakdown by rate
        
        Args:
            articles: List of Article instances
            
        Returns:
            List of dictionaries with rate-wise breakdown
        """
        rate_map = {}
        
        for article in articles:
            rate = article.article_rate
            
            if rate not in rate_map:
                rate_map[rate] = {
                    'rate': rate,
                    'article_type': article.article_type,
                    'count': 0,
                    'total_articles': 0,
                    'net_postage': Decimal('0.00'),
                    'total_gst': Decimal('0.00'),
                    'total_value': Decimal('0.00')
                }
            
            rate_map[rate]['count'] += 1
            rate_map[rate]['total_articles'] += article.article_count
            rate_map[rate]['net_postage'] += Decimal(str(article.net_postage))
            rate_map[rate]['total_gst'] += Decimal(str(article.total_gst))
            rate_map[rate]['total_value'] += Decimal(str(article.total_value))
        
        # Convert to list and round values
        summary = []
        for rate_data in rate_map.values():
            summary.append({
                'rate': rate_data['rate'],
                'article_type': rate_data['article_type'],
                'count': rate_data['count'],
                'total_articles': rate_data['total_articles'],
                'net_postage': float(rate_data['net_postage'].quantize(Decimal('0.01'))),
                'total_gst': float(rate_data['total_gst'].quantize(Decimal('0.01'))),
                'total_value': float(rate_data['total_value'].quantize(Decimal('0.01')))
            })
        
        # Sort by rate
        summary.sort(key=lambda x: x['rate'])
        
        return summary
    
    @staticmethod
    def validate_franking_amount(
        credit_before: float,
        credit_after: float,
        articles: List[Article]
    ) -> tuple[bool, str, float]:
        """
        Validate that franking amount matches calculated totals
        
        Args:
            credit_before: Credit meter before franking
            credit_after: Credit meter after franking
            articles: List of articles
            
        Returns:
            Tuple of (is_valid, message, difference)
        """
        franking_amount = credit_before - credit_after
        totals = GSTCalculator.calculate_docket_totals(articles)
        calculated_total = totals['grand_total']
        
        difference = abs(franking_amount - calculated_total)
        
        # Allow small rounding difference (0.05 rupees)
        if difference <= 0.05:
            return True, "Franking amount matches calculated total", difference
        else:
            return False, f"Mismatch: Franking amount ₹{franking_amount:.2f} vs Calculated ₹{calculated_total:.2f}", difference


# Example usage and testing
if __name__ == "__main__":
    print("GST Calculator Service Test\n")
    print("=" * 80)
    
    # Test single article calculation
    print("\n1. Single Article Calculation:")
    print("-" * 80)
    calc = GSTCalculator.calculate_article_gst(rate=22.42, count=25)
    for key, value in calc.items():
        print(f"{key:20s}: {value}")
    
    # Test creating articles
    print("\n2. Creating Article Objects:")
    print("-" * 80)
    articles = [
        GSTCalculator.create_article_from_input(2.50, 100, 20),
        GSTCalculator.create_article_from_input(6.00, 50, 50),
        GSTCalculator.create_article_from_input(22.42, 25, 50),
    ]
    
    for i, article in enumerate(articles, 1):
        print(f"\nArticle {i}:")
        print(f"  Type: {article.article_type}")
        print(f"  Rate: ₹{article.article_rate} × {article.article_count}")
        print(f"  Net Postage: ₹{article.net_postage:.2f}")
        print(f"  Total GST: ₹{article.total_gst:.2f}")
        print(f"  Total Value: ₹{article.total_value:.2f}")
    
    # Test docket totals
    print("\n3. Docket Totals:")
    print("-" * 80)
    totals = GSTCalculator.calculate_docket_totals(articles)
    for key, value in totals.items():
        if isinstance(value, float):
            print(f"{key:25s}: ₹{value:.2f}")
        else:
            print(f"{key:25s}: {value}")
    
    # Test rate breakdown
    print("\n4. Rate-wise Breakdown:")
    print("-" * 80)
    breakdown = GSTCalculator.get_rate_breakdown_summary(articles)
    for rate_data in breakdown:
        print(f"\nRate ₹{rate_data['rate']} ({rate_data['article_type']}):")
        print(f"  Lines: {rate_data['count']}")
        print(f"  Total Articles: {rate_data['total_articles']}")
        print(f"  Net Postage: ₹{rate_data['net_postage']:.2f}")
        print(f"  Total GST: ₹{rate_data['total_gst']:.2f}")
        print(f"  Total Value: ₹{rate_data['total_value']:.2f}")
    
    # Test franking validation
    print("\n5. Franking Amount Validation:")
    print("-" * 80)
    credit_before = 10000.00
    credit_after = credit_before - totals['grand_total']
    is_valid, msg, diff = GSTCalculator.validate_franking_amount(
        credit_before, credit_after, articles
    )
    print(f"Valid: {is_valid}")
    print(f"Message: {msg}")
    print(f"Difference: ₹{diff:.2f}")
