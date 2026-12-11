class Solution {
    public int findNumbers(int[] nums) {
        int count=0;
        for(int num: nums){
            int a=(int)Math.log10(Math.abs(num))+1;
            if(a%2==0){
                count+=1;
            }
        }
        return count;

    }
}
