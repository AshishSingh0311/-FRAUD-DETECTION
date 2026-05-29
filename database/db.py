"""
Database connection and operations
"""
import sqlite3
import logging
from pathlib import Path
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class Database:
    """Handle database connections and operations"""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.connection = None
    
    def connect(self):
        """Create database connection"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            logger.info(f"Connected to database: {self.db_path}")
            return self.connection
        except Exception as e:
            logger.error(f"Database connection error: {str(e)}")
            return None
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = self.connect()
        try:
            yield conn
        finally:
            self.disconnect()
    
    def execute_query(self, query, params=None):
        """Execute a query and return results"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Query execution error: {str(e)}")
            return None
    
    def insert_record(self, query, params):
        """Insert a record into database"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            logger.info("Record inserted successfully")
            return True
        except Exception as e:
            logger.error(f"Insert error: {str(e)}")
            self.connection.rollback()
            return False
    
    def update_record(self, query, params):
        """Update a record in database"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            logger.info("Record updated successfully")
            return True
        except Exception as e:
            logger.error(f"Update error: {str(e)}")
            self.connection.rollback()
            return False
