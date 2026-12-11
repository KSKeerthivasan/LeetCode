class Solution {
    public int countKeyChanges(String s) {
        int count=0;
        s=s.toLowerCase();
        char value=s.charAt(0);
        for(char c : s.toCharArray()){
            if(value !=c){
                count++;
                value =c;
            }
        }
        return count;
    }
}
