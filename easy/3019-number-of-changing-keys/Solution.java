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
        // for(int i=1;i<s.length();i++){
        //     if(value !=s.charAt(i)){
        //         count++;
        //     }
        //     value=s.charAt(i);
        // }
        return count;
    }
}
